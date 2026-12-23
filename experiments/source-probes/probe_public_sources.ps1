# SupplySentry2 Phase 2 — minimal public source probes
# One read-only GET request per source. No credentials. No response bodies are saved.
# Compatible with Windows PowerShell 5.1+ and PowerShell 7+.
# UTC timestamps are recorded at runtime.

$ErrorActionPreference = "Continue"
Add-Type -AssemblyName System.Net.Http

$httpClient = New-Object System.Net.Http.HttpClient
$httpClient.Timeout = [TimeSpan]::FromSeconds(35)
[void]$httpClient.DefaultRequestHeaders.UserAgent.ParseAdd("SupplySentry2-Phase2-ReadOnlyProbe/0.2")
[void]$httpClient.DefaultRequestHeaders.Accept.ParseAdd("*/*")

function Get-ShortValue {
    param([object]$Value, [int]$MaximumLength = 140)

    if ($null -eq $Value) { return $null }
    if ($Value -is [System.Array]) {
        return "[array; count=$($Value.Count)]"
    }
    if ($Value -is [System.Collections.IDictionary]) {
        return "[object; keys=$(@($Value.Keys) -join ',')]"
    }
    if ($Value -is [System.Management.Automation.PSCustomObject]) {
        return "[object; keys=$(@($Value.PSObject.Properties.Name) -join ',')]"
    }

    $text = [string]$Value
    if ($text.Length -gt $MaximumLength) {
        return $text.Substring(0, $MaximumLength) + "..."
    }
    return $text
}

function Get-JsonSummary {
    param([string]$Body)

    $parsed = ConvertFrom-Json -InputObject $Body -ErrorAction Stop
    $rootType = if ($parsed -is [System.Array]) { "Array" } else { "Object" }
    $topKeys = @()
    $recordList = @()
    $collectionName = $null

    if ($parsed -is [System.Array]) {
        $recordList = @($parsed)
        $collectionName = "(root array)"
    }
    else {
        $topKeys = @($parsed.PSObject.Properties.Name)
        foreach ($candidate in @("features", "articles", "events", "results", "items", "observations", "records")) {
            $property = $parsed.PSObject.Properties[$candidate]
            if ($null -ne $property -and $property.Value -is [System.Array]) {
                $recordList = @($property.Value)
                $collectionName = $candidate
                break
            }
        }

        if ($recordList.Count -eq 0) {
            $dataProperty = $parsed.PSObject.Properties["data"]
            if ($null -ne $dataProperty) {
                if ($dataProperty.Value -is [System.Array]) {
                    $recordList = @($dataProperty.Value)
                    $collectionName = "data"
                }
                elseif ($dataProperty.Value -is [System.Management.Automation.PSCustomObject]) {
                    foreach ($candidate in @("observed", "forecast", "features", "items")) {
                        $nested = $dataProperty.Value.PSObject.Properties[$candidate]
                        if ($null -ne $nested -and $nested.Value -is [System.Array]) {
                            $recordList = @($nested.Value)
                            $collectionName = "data.$candidate"
                            break
                        }
                    }
                }
            }
        }
    }

    $sampleFields = @()
    $sample = [ordered]@{}
    $geometrySummary = $null

    if ($recordList.Count -gt 0) {
        $sampleRecord = $recordList[0]
        $details = $sampleRecord

        # GeoJSON and ArcGIS commonly place source attributes under properties/attributes.
        if ($sampleRecord -is [System.Management.Automation.PSCustomObject]) {
            foreach ($wrapper in @("properties", "attributes")) {
                $nestedRecord = $sampleRecord.PSObject.Properties[$wrapper]
                if ($null -ne $nestedRecord -and $nestedRecord.Value -is [System.Management.Automation.PSCustomObject]) {
                    $details = $nestedRecord.Value
                    break
                }
            }

            $geometryProperty = $sampleRecord.PSObject.Properties["geometry"]
            if ($null -ne $geometryProperty -and $geometryProperty.Value -is [System.Management.Automation.PSCustomObject]) {
                # Include a short coordinate preview so lon/lat order can be inspected.
                $coordinateJson = ConvertTo-Json -InputObject $geometryProperty.Value.coordinates -Depth 8 -Compress
                if ($coordinateJson.Length -gt 180) {
                    $coordinateJson = $coordinateJson.Substring(0, 180) + "..."
                }
                $geometrySummary = [ordered]@{
                    Type = $geometryProperty.Value.type
                    CoordinatesPreview = $coordinateJson
                }
            }
        }

        if ($details -is [System.Management.Automation.PSCustomObject]) {
            $sampleFields = @($details.PSObject.Properties.Name)
            foreach ($property in $details.PSObject.Properties) {
                $sample[$property.Name] = Get-ShortValue -Value $property.Value
            }
        }
        elseif ($details -is [System.Collections.IDictionary]) {
            $sampleFields = @($details.Keys)
            foreach ($key in $details.Keys) {
                $sample[$key] = Get-ShortValue -Value $details[$key]
            }
        }
    }

    $nestedShapes = @()
    if ($parsed -isnot [System.Array]) {
        foreach ($property in $parsed.PSObject.Properties) {
            if ($property.Value -is [System.Management.Automation.PSCustomObject]) {
                $nestedSamples = [ordered]@{}
                foreach ($nestedProperty in $property.Value.PSObject.Properties) {
                    if ($nestedProperty.Value -is [System.Array]) {
                        $firstValues = @($nestedProperty.Value | Select-Object -First 3)
                        $nestedSamples[$nestedProperty.Name] = [ordered]@{
                            Count = $nestedProperty.Value.Count
                            FirstValues = $firstValues
                        }
                    }
                    else {
                        $nestedSamples[$nestedProperty.Name] = Get-ShortValue -Value $nestedProperty.Value
                    }
                }
                $nestedShapes += [PSCustomObject]@{
                    Name = $property.Name
                    Keys = @($property.Value.PSObject.Properties.Name)
                    Sample = $nestedSamples
                }
            }
            elseif ($property.Value -is [System.Array] -and $property.Value.Count -gt 0 -and $property.Value[0] -is [System.Array]) {
                $nestedShapes += [PSCustomObject]@{
                    Name = $property.Name
                    ArrayCount = $property.Value.Count
                    FirstArrayCount = $property.Value[0].Count
                }
            }
        }
    }

    return [PSCustomObject]@{
        ParseType = "JSON"
        RootType = $rootType
        TopLevelKeys = $topKeys
        Collection = $collectionName
        RecordCount = if ($collectionName) { $recordList.Count } else { $null }
        SampleFieldNames = $sampleFields
        SampleRecord = $sample
        Geometry = $geometrySummary
        NestedShapes = $nestedShapes
    }
}

function Invoke-SourceProbe {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$Uri
    )

    $startedUtc = [DateTimeOffset]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffZ")
    Write-Host ""
    Write-Host "===== $Name =====" -ForegroundColor Cyan
    Write-Host "Request UTC: $startedUtc"
    Write-Host "URL: $Uri"

    $response = $null
    try {
        $response = $httpClient.GetAsync($Uri).GetAwaiter().GetResult()
        $body = $response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
        $statusCode = [int]$response.StatusCode
        $contentType = if ($null -ne $response.Content.Headers.ContentType) {
            $response.Content.Headers.ContentType.ToString()
        } else {
            "(not supplied)"
        }
        $byteCount = [System.Text.Encoding]::UTF8.GetByteCount($body)

        Write-Host "HTTP status: $statusCode"
        Write-Host "Reason: $($response.ReasonPhrase)"
        Write-Host "Content-Type: $contentType"
        Write-Host "Body bytes (UTF-8 estimate): $byteCount"

        if ($statusCode -eq 429) {
            Write-Warning "HTTP 429 received. Stopping the remaining probes to respect the provider's rate limit."
            $script:stopProbes = $true
            Write-Host "Rate-limit response beginning: $(Get-ShortValue -Value $body -MaximumLength 350)"
            return
        }

        if ([string]::IsNullOrWhiteSpace($body)) {
            Write-Host "Body: empty"
            return
        }

        $trimmed = $body.TrimStart()
        if ($trimmed.StartsWith("{") -or $trimmed.StartsWith("[")) {
            try {
                $summary = Get-JsonSummary -Body $body
                $summary | ConvertTo-Json -Depth 8
            }
            catch {
                Write-Host "JSON parse error: $($_.Exception.Message)"
                Write-Host "Response beginning: $(Get-ShortValue -Value $body -MaximumLength 500)"
            }
        }
        elseif ($trimmed.StartsWith("<")) {
            try {
                [xml]$xml = $body
                $itemNodes = @($xml.SelectNodes("//*[local-name()='item' or local-name()='entry']"))
                $firstItem = $null
                if ($itemNodes.Count -gt 0) {
                    $firstItem = [ordered]@{}
                    foreach ($child in $itemNodes[0].ChildNodes) {
                        if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element) {
                            $firstItem[$child.LocalName] = Get-ShortValue -Value $child.InnerText
                        }
                    }
                }

                $titleNode = $xml.SelectSingleNode("//*[local-name()='channel']/*[local-name()='title'] | /*[local-name()='feed']/*[local-name()='title']")
                $feedTitle = if ($null -ne $titleNode) { $titleNode.InnerText } else { $null }

                [PSCustomObject]@{
                    ParseType = "XML/RSS"
                    RootElement = $xml.DocumentElement.LocalName
                    FeedTitle = Get-ShortValue -Value $feedTitle
                    EntryCount = $itemNodes.Count
                    FirstEntry = $firstItem
                } | ConvertTo-Json -Depth 6
            }
            catch {
                Write-Host "XML parse error: $($_.Exception.Message)"
                Write-Host "Response beginning: $(Get-ShortValue -Value $body -MaximumLength 500)"
            }
        }
        else {
            Write-Host "Response beginning: $(Get-ShortValue -Value $body -MaximumLength 500)"
        }
    }
    catch {
        Write-Host "Request error: $($_.Exception.GetType().FullName): $($_.Exception.Message)"
        Write-Host "Request UTC: $startedUtc"
    }
    finally {
        if ($null -ne $response) { $response.Dispose() }
    }
}

$gdacsToDate = [DateTime]::UtcNow.Date.ToString("yyyy-MM-dd")
$gdacsFromDate = [DateTime]::UtcNow.Date.AddDays(-7).ToString("yyyy-MM-dd")

$probes = @(
    @{
        Name = "GDACS events - previous seven UTC days"
        Uri = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH?eventlist=EQ%3BTC%3BFL&fromdate=$gdacsFromDate&todate=$gdacsToDate&alertlevel=red%3Borange%3Bgreen"
    },
    @{
        Name = "Open-Meteo Marine - Chennai"
        Uri = "https://marine-api.open-meteo.com/v1/marine?latitude=13.0827&longitude=80.2707&hourly=wave_height,wave_direction,wave_period&forecast_days=1"
    },
    @{
        Name = "IMF PortWatch - Daily ports sample"
        Uri = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=1%3D1&outFields=*&returnGeometry=false&resultRecordCount=3&f=json"
    },
    @{
        Name = "IMD Port Warning"
        Uri = "https://api.imd.gov.in/api/v1/portwarning"
    },
    @{
        Name = "IMD Sea Area Bulletin"
        Uri = "https://api.imd.gov.in/api/v1/seabulletin"
    },
    @{
        Name = "IMD Coastal Bulletin - includes port signal"
        Uri = "https://api.imd.gov.in/api/v1/coastalbulletin"
    },
    @{
        Name = "NGA World Port Index - three sample records"
        Uri = "https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer/0/query?where=1%3D1&outFields=*&returnGeometry=true&resultRecordCount=3&f=pjson"
    },
    @{
        Name = "AviationWeather METAR - Chennai VOMM"
        Uri = "https://aviationweather.gov/api/site/metar?ids=VOMM&format=json"
    },
    @{
        Name = "USGS earthquakes - past day GeoJSON"
        Uri = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson"
    },
    @{
        Name = "Copernicus EMS - first three mapping activations"
        Uri = "https://mapping.emergency.copernicus.eu/activations/api/activations/?limit=3"
    },
    @{
        Name = "GloFAS - published product download API index"
        Uri = "https://european-flood.emergency.copernicus.eu/api/fms/download/glofas/"
    },
    @{
        Name = "Google News RSS - supply-chain disruption search"
        Uri = "https://news.google.com/rss/search?q=%22port%20closure%22%20OR%20%22road%20closure%22%20OR%20%22airport%20closure%22&hl=en-IN&gl=IN&ceid=IN:en"
    },
    @{
        Name = "GDELT DOC 2.0 - supply-chain disruption search"
        Uri = "https://api.gdeltproject.org/api/v2/doc/doc?query=%22port%20closure%22%20OR%20%22transport%20disruption%22&mode=ArtList&format=json&maxrecords=5&timespan=7d&sort=DateDesc"
    },
    @{
        Name = "UKMTO legacy endpoint - supplied in project brief; unverified"
        Uri = "https://sccd.royalnavy.mod.uk/api/ukmto/all"
    }
)

Write-Host "SupplySentry2 Phase 2 public-source probe run" -ForegroundColor Green
Write-Host "Start UTC: $([DateTimeOffset]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ'))"
Write-Host "Requests: $($probes.Count); one GET per URL; no credentials; no response files."
Write-Host "If a provider returns 429, stop. Do not rerun to probe its rate limit."

$script:stopProbes = $false
foreach ($probe in $probes) {
    if ($script:stopProbes) {
        Write-Warning "Remaining source probes skipped after HTTP 429."
        break
    }
    Invoke-SourceProbe -Name $probe.Name -Uri $probe.Uri
}

Write-Host ""
Write-Host "Finished UTC: $([DateTimeOffset]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ'))" -ForegroundColor Green
Write-Host "A successful HTTP response is not an integration approval. Review data meaning, fields, timestamps, geometry and usage terms."

$httpClient.Dispose()
