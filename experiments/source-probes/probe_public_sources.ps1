# SupplySentry2 Phase 2 — minimal public source probes
# One read-only request per source. No credentials. No response bodies are saved.
# Tested manually by the user from Windows PowerShell; UTC timestamps are recorded at runtime.

$ErrorActionPreference = "Continue"
$headers = @{
    "User-Agent" = "SupplySentry2-Phase2-ReadOnlyProbe/0.1 (academic source feasibility)"
    "Accept" = "application/json, application/geo+json, application/xml, application/rss+xml, */*"
}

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
        foreach ($candidate in @("features", "results", "items", "observations", "records")) {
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
    if ($recordList.Count -gt 0 -and $recordList[0] -is [System.Management.Automation.PSCustomObject]) {
        $sampleFields = @($recordList[0].PSObject.Properties.Name)
        foreach ($property in $recordList[0].PSObject.Properties) {
            $sample[$property.Name] = Get-ShortValue -Value $property.Value
        }
    }
    elseif ($recordList.Count -gt 0 -and $recordList[0] -is [System.Collections.IDictionary]) {
        $sampleFields = @($recordList[0].Keys)
        foreach ($key in $recordList[0].Keys) {
            $sample[$key] = Get-ShortValue -Value $recordList[0][$key]
        }
    }

    $nestedShapes = @()
    if ($parsed -isnot [System.Array]) {
        foreach ($property in $parsed.PSObject.Properties) {
            if ($property.Value -is [System.Management.Automation.PSCustomObject]) {
                $nestedShapes += [PSCustomObject]@{
                    Name = $property.Name
                    Keys = @($property.Value.PSObject.Properties.Name)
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

    try {
        $response = Invoke-WebRequest -Uri $Uri -Method Get -Headers $headers -TimeoutSec 35 -UseBasicParsing -ErrorAction Stop
        $body = [string]$response.Content
        $contentType = [string]$response.Headers["Content-Type"]
        $statusCode = [int]$response.StatusCode
        $byteCount = [System.Text.Encoding]::UTF8.GetByteCount($body)

        Write-Host "HTTP status: $statusCode"
        Write-Host "Content-Type: $contentType"
        Write-Host "Body bytes (UTF-8 estimate): $byteCount"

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
                [PSCustomObject]@{
                    ParseType = "XML/RSS"
                    RootElement = $xml.DocumentElement.LocalName
                    FeedTitle = Get-ShortValue -Value $xml.SelectSingleNode("//*[local-name()='channel']/*[local-name()='title'] | /*[local-name()='feed']/*[local-name()='title']").InnerText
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
        $statusCode = $null
        $responseBody = $null

        try {
            if ($null -ne $_.Exception.Response) {
                $statusCode = [int]$_.Exception.Response.StatusCode
                $stream = $_.Exception.Response.GetResponseStream()
                if ($null -ne $stream) {
                    $reader = New-Object System.IO.StreamReader($stream)
                    $responseBody = $reader.ReadToEnd()
                    $reader.Dispose()
                }
            }
        }
        catch { }

        Write-Host "Request error: $($_.Exception.Message)"
        if ($null -ne $statusCode) { Write-Host "HTTP status: $statusCode" }
        if (-not [string]::IsNullOrWhiteSpace($responseBody)) {
            Write-Host "Error response beginning: $(Get-ShortValue -Value $responseBody -MaximumLength 500)"
        }
        Write-Host "Request UTC: $startedUtc"
    }
}

$probes = @(
    @{
        Name = "GDACS recent events"
        Uri = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/EVENTS4APP"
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

foreach ($probe in $probes) {
    Invoke-SourceProbe -Name $probe.Name -Uri $probe.Uri
}

Write-Host ""
Write-Host "Finished UTC: $([DateTimeOffset]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ'))" -ForegroundColor Green
Write-Host "A successful HTTP response is not an integration approval. Review data meaning, fields, timestamps, geometry and usage terms."
