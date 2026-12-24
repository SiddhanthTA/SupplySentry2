# SupplySentry2 Stage B2 — focused multi-region pilot-candidate probes
# Windows PowerShell 5.1+ and PowerShell 7+
# Read-only GET requests only. No credentials are requested or stored.
# This script is intentionally small and does not download or save response bodies.
# Run from the repository root. Share sanitized output only.

$ErrorActionPreference = "Stop"
$script:UserAgent = "SupplySentry2-B2-Pilot-Feasibility/1.0"
$script:RequestTimeoutSec = 35

function New-QueryUri {
    param(
        [Parameter(Mandatory = $true)][string]$BaseUri,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Parameters
    )

    $query = @(
        foreach ($entry in $Parameters.GetEnumerator()) {
            ([uri]::EscapeDataString([string]$entry.Key) + "=" +
             [uri]::EscapeDataString([string]$entry.Value))
        }
    ) -join "&"

    return ($BaseUri + "?" + $query)
}

function Invoke-ReadOnlyGet {
    param([Parameter(Mandatory = $true)][string]$Name,
          [Parameter(Mandatory = $true)][string]$Uri)

    Write-Host ""
    Write-Host "===== $Name =====" -ForegroundColor Cyan
    Write-Host "Request UTC: $([DateTimeOffset]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ'))"

    try {
        $response = Invoke-WebRequest -Uri $Uri -Method Get -Headers @{ "User-Agent" = $script:UserAgent; "Accept" = "application/json" } -TimeoutSec $script:RequestTimeoutSec -UseBasicParsing -ErrorAction Stop
        $status = [int]$response.StatusCode
        $contentType = if ($response.Headers["Content-Type"]) { [string]$response.Headers["Content-Type"] } else { "(not supplied)" }

        Write-Host "HTTP status: $status"
        Write-Host "Content-Type: $contentType"
        Write-Host "Body bytes: $([System.Text.Encoding]::UTF8.GetByteCount([string]$response.Content))"

        if ($status -eq 204 -or [string]::IsNullOrWhiteSpace([string]$response.Content)) {
            Write-Host "No response body. Treat according to the provider's documented status semantics."
            return $null
        }

        try {
            return (ConvertFrom-Json -InputObject ([string]$response.Content) -ErrorAction Stop)
        }
        catch {
            $preview = [string]$response.Content
            if ($preview.Length -gt 350) { $preview = $preview.Substring(0, 350) + "..." }
            Write-Host "Response was not valid JSON. Preview: $preview"
            return $null
        }
    }
    catch {
        $status = $null
        $contentType = $null
        $body = $null

        if ($null -ne $_.Exception.Response) {
            try { $status = [int]$_.Exception.Response.StatusCode } catch {}
            try { $contentType = [string]$_.Exception.Response.ContentType } catch {}
            try {
                $stream = $_.Exception.Response.GetResponseStream()
                if ($null -ne $stream) {
                    $reader = New-Object System.IO.StreamReader($stream)
                    $body = $reader.ReadToEnd()
                    $reader.Dispose()
                }
            } catch {}
        }

        if ($null -ne $status) { Write-Host "HTTP status: $status" }
        if ($null -ne $contentType) { Write-Host "Content-Type: $contentType" }
        Write-Host "Request error: $($_.Exception.GetType().FullName): $($_.Exception.Message)"

        if ($status -eq 429) {
            Write-Warning "Provider rate limit received. Stop this script; do not rerun immediately."
            $script:StopAfterRateLimit = $true
        }

        if (-not [string]::IsNullOrWhiteSpace($body)) {
            $preview = $body
            if ($preview.Length -gt 250) { $preview = $preview.Substring(0, 250) + "..." }
            Write-Host "Error response preview: $preview"
        }
        return $null
    }
}

function Get-ArrayRecords {
    param([object]$Value)

    if ($null -eq $Value) { return @() }
    if ($Value -is [System.Array]) { return @($Value) }

    foreach ($propertyName in @("features", "results", "data", "items", "observations", "records")) {
        $property = $Value.PSObject.Properties[$propertyName]
        if ($null -ne $property -and $property.Value -is [System.Array]) {
            return @($property.Value)
        }
    }
    return @()
}

function Get-FeatureAttributes {
    param([object]$Feature)

    if ($null -eq $Feature) { return $null }
    foreach ($name in @("attributes", "properties")) {
        $property = $Feature.PSObject.Properties[$name]
        if ($null -ne $property -and $null -ne $property.Value) {
            return $property.Value
        }
    }
    return $Feature
}

function Show-CompactRecords {
    param([string]$Name, [object[]]$Records, [int]$MaxRecords = 3)

    Write-Host "$Name record count: $($Records.Count)"
    $shown = 0
    foreach ($record in $Records) {
        if ($shown -ge $MaxRecords) { break }
        $attributes = Get-FeatureAttributes -Feature $record
        if ($null -ne $attributes) { $attributes | ConvertTo-Json -Depth 5 }
        $shown++
    }
}

$script:StopAfterRateLimit = $false
$runStart = [DateTimeOffset]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffZ")
Write-Host "SupplySentry2 focused five-region pilot-candidate and news-coverage probe" -ForegroundColor Green
Write-Host "Candidates: Chennai/Kamarajar (VOMM), Mumbai/JNPA (VABB), Visakhapatnam (VOVZ), Kolkata/Haldia (VECC), Cochin/Kochi (VOCI)"
Write-Host "Start UTC: $runStart"
Write-Host "Read-only requests only. No API keys, passwords or cookies are used."
Write-Host "Do not run this alongside probe_public_sources.ps1 in the same test session."

# 1. PortWatch reference layer metadata
$portRefBase = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/PortWatch_ports_database/FeatureServer/0"
$portRefMeta = Invoke-ReadOnlyGet -Name "PortWatch port-reference layer metadata" -Uri (New-QueryUri -BaseUri $portRefBase -Parameters @{ f = "pjson" })

if (-not $script:StopAfterRateLimit) {
    $fields = @()
    if ($null -ne $portRefMeta -and $null -ne $portRefMeta.fields) {
        $fields = @($portRefMeta.fields | ForEach-Object { [PSCustomObject]@{ Name = $_.name; Type = $_.type } })
    }
    Write-Host "Port-reference fields:"
    $fields | ConvertTo-Json -Depth 4

    # Query India port rows, then filter locally by name.
    $portRefParams = @{
        where = "ISO3='IND'"
        outFields = "portid,portname,country,ISO3,lat,lon,LOCODE"
        returnGeometry = "false"
        resultRecordCount = "1000"
        f = "json"
    }
    $portRefsResponse = $null
    if (-not $script:StopAfterRateLimit) {
        $portRefsResponse = Invoke-ReadOnlyGet -Name "PortWatch India port-reference rows" -Uri (New-QueryUri -BaseUri ($portRefBase + "/query") -Parameters $portRefParams)
    }
    $allIndiaPorts = @(Get-ArrayRecords -Value $portRefsResponse)
    $targetPorts = @(
        foreach ($feature in $allIndiaPorts) {
            $a = Get-FeatureAttributes -Feature $feature
            if ($null -ne $a -and ([string]$a.portname -match "(?i)Chennai|Madras|Kamarajar|Ennore|Mumbai|Bombay|Jawaharlal Nehru|JNPA|Nhava Sheva|Visakhapatnam|Vishakhapatnam|Vizag|Kolkata|Calcutta|Haldia|Cochin|Kochi")) { $a }
        }
    )

    Write-Host "India reference rows returned: $($allIndiaPorts.Count)"
    Write-Host "Matching candidate-region port reference rows: $($targetPorts.Count)"
    $targetPorts | Select-Object portid,portname,country,ISO3,lat,lon,LOCODE | ConvertTo-Json -Depth 5

    if ($null -ne $portRefsResponse -and $null -ne $portRefsResponse.exceededTransferLimit) {
        Write-Host "Port reference exceededTransferLimit: $($portRefsResponse.exceededTransferLimit)"
    }

    # 2. Daily table metadata and latest five observations for each matched port.
    $dailyBase = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0"
    $dailyMeta = $null
    if (-not $script:StopAfterRateLimit) {
        $dailyMeta = Invoke-ReadOnlyGet -Name "PortWatch daily-port table metadata" -Uri (New-QueryUri -BaseUri $dailyBase -Parameters @{ f = "pjson" })
    }

    $dailyPortIdType = $null
    if ($null -ne $dailyMeta -and $null -ne $dailyMeta.fields) {
        $idField = @($dailyMeta.fields | Where-Object { $_.name -eq "portid" } | Select-Object -First 1)
        if ($idField.Count -gt 0) { $dailyPortIdType = [string]$idField[0].type }
    }
    Write-Host "Daily table portid field type: $dailyPortIdType"

    foreach ($port in $targetPorts) {
        if ($script:StopAfterRateLimit) { break }
        $portId = [string]$port.portid
        if ([string]::IsNullOrWhiteSpace($portId)) { continue }

        if ($dailyPortIdType -match "String") {
            $safeId = $portId.Replace("'", "''")
            $where = "portid='$safeId'"
        } else {
            $where = "portid=$portId"
        }

        $dailyParams = @{
            where = $where
            outFields = "*"
            returnGeometry = "false"
            orderByFields = "date DESC"
            resultRecordCount = "5"
            f = "json"
        }
        $dailyResponse = Invoke-ReadOnlyGet -Name ("PortWatch latest daily rows — " + [string]$port.portname + " (ID " + $portId + ")") -Uri (New-QueryUri -BaseUri ($dailyBase + "/query") -Parameters $dailyParams)
        $dailyRows = @(Get-ArrayRecords -Value $dailyResponse)
        Show-CompactRecords -Name ("Daily rows for " + [string]$port.portname) -Records $dailyRows -MaxRecords 5

        if ($null -ne $dailyResponse -and $null -ne $dailyResponse.exceededTransferLimit) {
            Write-Host "Daily exceededTransferLimit: $($dailyResponse.exceededTransferLimit)"
        }
    }

    # 2b. Open-Meteo Marine: one forecast sample per candidate region,
    # using a matching PortWatch port coordinate (not an arbitrary city-centre point).
    $marineGroups = @(
        @{ Name = "Chennai/Kamarajar"; Pattern = "(?i)Chennai|Madras|Kamarajar|Ennore" },
        @{ Name = "Mumbai/JNPA"; Pattern = "(?i)Mumbai|Bombay|Jawaharlal Nehru|JNPA|Nhava Sheva" },
        @{ Name = "Visakhapatnam"; Pattern = "(?i)Visakhapatnam|Vishakhapatnam|Vizag" },
        @{ Name = "Kolkata/Haldia"; Pattern = "(?i)Kolkata|Calcutta|Haldia" },
        @{ Name = "Cochin/Kochi"; Pattern = "(?i)Cochin|Kochi" }
    )

    foreach ($group in $marineGroups) {
        if ($script:StopAfterRateLimit) { break }
        $matchingPort = @($targetPorts | Where-Object { [string]$_.portname -match $group.Pattern } | Select-Object -First 1)
        if ($matchingPort.Count -eq 0) {
            Write-Host "Open-Meteo Marine skipped for $($group.Name): no matching PortWatch coordinate was returned."
            continue
        }

        $latitude = $matchingPort[0].lat
        $longitude = $matchingPort[0].lon
        if ($null -eq $latitude -or $null -eq $longitude) {
            Write-Host "Open-Meteo Marine skipped for $($group.Name): PortWatch coordinate is missing."
            continue
        }

        $marineUri = New-QueryUri -BaseUri "https://marine-api.open-meteo.com/v1/marine" -Parameters @{
            latitude = $latitude
            longitude = $longitude
            hourly = "wave_height,wave_direction,wave_period"
            forecast_days = "1"
        }
        $marineResponse = Invoke-ReadOnlyGet -Name ("Open-Meteo Marine — " + $group.Name + " (reference: " + [string]$matchingPort[0].portname + ")") -Uri $marineUri
        if ($null -ne $marineResponse) {
            Write-Host "Returned model/grid coordinates: latitude=$($marineResponse.latitude), longitude=$($marineResponse.longitude)"
            if ($null -ne $marineResponse.hourly) {
                $times = @($marineResponse.hourly.time)
                $sampleCount = [Math]::Min(3, $times.Count)
                $hourlySample = @(
                    for ($i = 0; $i -lt $sampleCount; $i++) {
                        [PSCustomObject]@{
                            time = $times[$i]
                            wave_height = @($marineResponse.hourly.wave_height)[$i]
                            wave_direction = @($marineResponse.hourly.wave_direction)[$i]
                            wave_period = @($marineResponse.hourly.wave_period)[$i]
                        }
                    }
                )
                $hourlySample | ConvertTo-Json -Depth 4
            } else {
                $marineResponse | ConvertTo-Json -Depth 4
            }
        }
    }

    if ($targetPorts.Count -eq 0) {
        Write-Warning "No matching candidate port names found in returned Indian reference rows. This does not prove PortWatch lacks the ports: inspect the row count, query limit, aliases and provider naming convention first."
    }
}

# 3. IMD v1 marine endpoints. A 401/403 is an access finding, not an instruction to bypass it.
$imdEndpoints = @(
    @{ Name = "IMD Port Warning v1"; Uri = "https://api.imd.gov.in/api/v1/portwarning" },
    @{ Name = "IMD Sea Area Bulletin v1"; Uri = "https://api.imd.gov.in/api/v1/seabulletin" },
    @{ Name = "IMD Coastal Bulletin v1"; Uri = "https://api.imd.gov.in/api/v1/coastalbulletin" }
)

$candidateTextPattern = "(?i)Chennai|Madras|Tamil.?Nadu|Tamilnadu|Kamarajar|Ennore|Mumbai|Bombay|Maharashtra|Konkan|Jawaharlal Nehru|JNPA|Nhava Sheva|Visakhapatnam|Vishakhapatnam|Vizag|Andhra Pradesh|Kolkata|Calcutta|Haldia|West Bengal|Cochin|Kochi|Kerala|Bay of Bengal|Arabian Sea"

foreach ($endpoint in $imdEndpoints) {
    if ($script:StopAfterRateLimit) { break }
    $imdResponse = Invoke-ReadOnlyGet -Name $endpoint.Name -Uri $endpoint.Uri
    if ($null -ne $imdResponse) {
        Write-Host "Top-level keys: $(@($imdResponse.PSObject.Properties.Name) -join ', ')"
        $imdRecords = @(Get-ArrayRecords -Value $imdResponse)
        $localMatches = @(
            foreach ($record in $imdRecords) {
                $attributes = Get-FeatureAttributes -Feature $record
                if ($null -ne $attributes) {
                    $textValue = $attributes | ConvertTo-Json -Depth 7 -Compress
                    if ($textValue -match $candidateTextPattern) { $attributes }
                }
            }
        )
        if ($localMatches.Count -gt 0) {
            Show-CompactRecords -Name ($endpoint.Name + " candidate-region matches") -Records $localMatches -MaxRecords 10
        } elseif ($imdRecords.Count -gt 0) {
            Write-Host "No candidate-name match in the returned bulletin list. Showing up to two records for schema inspection; this does not prove lack of geographic coverage."
            Show-CompactRecords -Name ($endpoint.Name + " schema samples") -Records $imdRecords -MaxRecords 2
        } else {
            $imdResponse | ConvertTo-Json -Depth 5
        }
    }
}

# 4. IMD district-wise warning and nowcast products.
# These are district/station weather-risk products, not transport closure records.
$imdDistrictEndpoints = @(
    @{ Name = "IMD District-wise Warnings"; Uri = "https://api.imd.gov.in/api/v1/districtwarning" },
    @{ Name = "IMD District-wise Nowcast"; Uri = "https://api.imd.gov.in/api/v1/districtnowcast" }
)
$districtPattern = "(?i)Chennai|Tiruvallur|Chengalpattu|Kancheepuram|Mumbai|Thane|Raigad|Palghar|Visakhapatnam|Vishakhapatnam|Vizag|Kolkata|Howrah|Hooghly|North 24 Parganas|South 24 Parganas|Purba Medinipur|East Midnapore|Ernakulam|Alappuzha|Kottayam"

foreach ($endpoint in $imdDistrictEndpoints) {
    if ($script:StopAfterRateLimit) { break }
    $districtResponse = Invoke-ReadOnlyGet -Name $endpoint.Name -Uri $endpoint.Uri
    if ($null -ne $districtResponse) {
        $districtRecords = @(Get-ArrayRecords -Value $districtResponse)
        $districtMatches = @(
            foreach ($record in $districtRecords) {
                $attributes = Get-FeatureAttributes -Feature $record
                if ($null -ne $attributes) {
                    $recordText = $attributes | ConvertTo-Json -Depth 6 -Compress
                    if ($recordText -match $districtPattern) { $attributes }
                }
            }
        )
        Write-Host "$($endpoint.Name) records returned: $($districtRecords.Count)"
        Write-Host "$($endpoint.Name) candidate district matches: $($districtMatches.Count)"
        if ($districtMatches.Count -gt 0) {
            Show-CompactRecords -Name ($endpoint.Name + " candidate district matches") -Records $districtMatches -MaxRecords 25
        } elseif ($districtRecords.Count -gt 0) {
            Write-Host "No candidate district-name match. Showing two schema examples; this does not prove no geographic coverage."
            Show-CompactRecords -Name ($endpoint.Name + " schema examples") -Records $districtRecords -MaxRecords 2
        } else {
            $districtResponse | ConvertTo-Json -Depth 5
        }
    }
}

# 4b. IMD River Basin Quantitative Precipitation Forecast (QPF).
# This is a five-day rainfall forecast by river basin/sub-basin, not a river level or flood warning.
if (-not $script:StopAfterRateLimit) {
    $basinResponse = Invoke-ReadOnlyGet -Name "IMD River Basin QPF (five-day)" -Uri "https://api.imd.gov.in/api/v1/basinqpf"
    if ($null -ne $basinResponse) {
        $basinRecords = @(Get-ArrayRecords -Value $basinResponse)
        $basinPattern = "(?i)Maharashtra|Tamil.?Nadu|Andhra Pradesh|West Bengal|Kerala|Godavari|Krishna|Mahanadi|Ganga|Brahmaputra|Cauvery|Cauvery|Pennar|Periyar|Bharathapuzha|Narmada|Tapi"
        $basinMatches = @(
            foreach ($record in $basinRecords) {
                $attributes = Get-FeatureAttributes -Feature $record
                if ($null -ne $attributes) {
                    $recordText = $attributes | ConvertTo-Json -Depth 6 -Compress
                    if ($recordText -match $basinPattern) { $attributes }
                }
            }
        )
        Write-Host "IMD basin-QPF records returned: $($basinRecords.Count)"
        Write-Host "Candidate-region basin matches: $($basinMatches.Count)"
        if ($basinMatches.Count -gt 0) {
            Show-CompactRecords -Name "IMD candidate basin-QPF records" -Records $basinMatches -MaxRecords 20
        } elseif ($basinRecords.Count -gt 0) {
            Write-Host "No candidate basin-name match. Showing two schema examples; this does not prove absence of geographic coverage."
            Show-CompactRecords -Name "IMD basin-QPF schema examples" -Records $basinRecords -MaxRecords 2
        } else {
            $basinResponse | ConvertTo-Json -Depth 5
        }
    }
}

# 5. India-specific supplementary hazard sources: CWC and INCOIS.
# These requests inspect a public web portal and a public ERDDAP catalog.
# They do not download gridded forecast files or infer local impacts.

if (-not $script:StopAfterRateLimit) {
    Write-Host ""
    Write-Host "===== CWC Advisory Flood Forecast portal freshness =====" -ForegroundColor Cyan
    Write-Host "Request UTC: $([DateTimeOffset]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ'))"
    try {
        $cwcResponse = Invoke-WebRequest -Uri "https://aff.india-water.gov.in/home.php" -Method Get -Headers @{ "User-Agent" = $script:UserAgent; "Accept" = "text/html" } -TimeoutSec $script:RequestTimeoutSec -UseBasicParsing -ErrorAction Stop
        Write-Host "HTTP status: $([int]$cwcResponse.StatusCode)"
        Write-Host "Content-Type: $($cwcResponse.Headers['Content-Type'])"
        $lastRun = [regex]::Match([string]$cwcResponse.Content, "Last model run:([^<]+)", [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
        if ($lastRun.Success) {
            Write-Host "Portal Last model run: $($lastRun.Groups[1].Value.Trim())"
        } else {
            Write-Host "No visible Last model run field found. The portal may render data with JavaScript."
        }
        Write-Host "CWC page body bytes: $([System.Text.Encoding]::UTF8.GetByteCount([string]$cwcResponse.Content))"
        $scriptRefs = @([regex]::Matches([string]$cwcResponse.Content, '<script[^>]+src=["'']([^"'']+)["'']', [System.Text.RegularExpressions.RegexOptions]::IgnoreCase))
        Write-Host "CWC script references found: $($scriptRefs.Count)"
        foreach ($scriptRef in ($scriptRefs | Select-Object -First 20)) {
            Write-Host ("Script: " + $scriptRef.Groups[1].Value)
        }
    }
    catch {
        $cwcStatus = $null
        try { if ($null -ne $_.Exception.Response) { $cwcStatus = [int]$_.Exception.Response.StatusCode } } catch {}
        if ($null -ne $cwcStatus) { Write-Host "HTTP status: $cwcStatus" }
        Write-Host "CWC portal error: $($_.Exception.GetType().FullName): $($_.Exception.Message)"
        if ($cwcStatus -eq 429) { $script:StopAfterRateLimit = $true }
    }
}

if (-not $script:StopAfterRateLimit) {
    Write-Host ""
    Write-Host "===== INCOIS ERDDAP dataset search — wave =====" -ForegroundColor Cyan
    Write-Host "Request UTC: $([DateTimeOffset]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ'))"
    $incoisUri = "https://erddap.incois.gov.in/erddap/search/advanced.csv?page=1&itemsPerPage=1000&searchFor=wave"
    try {
        $incoisResponse = Invoke-WebRequest -Uri $incoisUri -Method Get -Headers @{ "User-Agent" = $script:UserAgent; "Accept" = "text/csv" } -TimeoutSec $script:RequestTimeoutSec -UseBasicParsing -ErrorAction Stop
        Write-Host "HTTP status: $([int]$incoisResponse.StatusCode)"
        Write-Host "Content-Type: $($incoisResponse.Headers['Content-Type'])"
        Write-Host "Catalog body bytes: $([System.Text.Encoding]::UTF8.GetByteCount([string]$incoisResponse.Content))"

        try {
            $incoisRows = @(ConvertFrom-Csv -InputObject ([string]$incoisResponse.Content) -ErrorAction Stop)
            Write-Host "Catalog rows parsed: $($incoisRows.Count)"
            if ($incoisRows.Count -gt 0) {
                Write-Host "Catalog columns: $(@($incoisRows[0].PSObject.Properties.Name) -join ', ')"
                $incoisMatches = @(
                    $incoisRows | Where-Object {
                        ($_ | ConvertTo-Json -Depth 4 -Compress) -match "(?i)wave|wind|current|ocean|surge|swell|tide|tsunami|forecast|rain|sea"
                    } | Select-Object -First 20
                )
                Write-Host "Potential wave/ocean/weather dataset matches: $($incoisMatches.Count)"
                if ($incoisMatches.Count -gt 0) {
                    $incoisMatches | Format-List *
                } else {
                    $incoisRows | Select-Object -First 10 | Format-List *
                }
            }
        }
        catch {
            Write-Host "CSV parser note: $($_.Exception.Message)"
            $preview = [string]$incoisResponse.Content
            if ($preview.Length -gt 2500) { $preview = $preview.Substring(0, 2500) + "..." }
            Write-Host "Catalog response preview:"
            Write-Host $preview
        }
    }
    catch {
        $incoisStatus = $null
        try { if ($null -ne $_.Exception.Response) { $incoisStatus = [int]$_.Exception.Response.StatusCode } } catch {}
        if ($null -ne $incoisStatus) { Write-Host "HTTP status: $incoisStatus" }
        Write-Host "INCOIS ERDDAP catalog error: $($_.Exception.GetType().FullName): $($_.Exception.Message)"
        if ($incoisStatus -eq 429) { $script:StopAfterRateLimit = $true }
    }
}

# 6. GDACS: one global seven-day event sample for schema/geometry inspection.
# This is not yet a local-impact decision; geometry must be checked against pilot assets later.
$gdacsFromDate = [DateTime]::UtcNow.Date.AddDays(-7).ToString("yyyy-MM-dd")
$gdacsToDate = [DateTime]::UtcNow.Date.ToString("yyyy-MM-dd")
$gdacsUri = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH?eventlist=EQ%3BTC%3BFL&fromdate=$gdacsFromDate&todate=$gdacsToDate&alertlevel=red%3Borange%3Bgreen"
$gdacsResponse = $null
if (-not $script:StopAfterRateLimit) {
    $gdacsResponse = Invoke-ReadOnlyGet -Name "GDACS global hazard events — previous seven UTC days" -Uri $gdacsUri
}
if ($null -ne $gdacsResponse) {
    $gdacsRecords = @(Get-ArrayRecords -Value $gdacsResponse)
    Write-Host "GDACS event features returned: $($gdacsRecords.Count)"
    $shown = 0
    foreach ($feature in $gdacsRecords) {
        if ($shown -ge 5) { break }
        $feature | Select-Object type,id,geometry,properties | ConvertTo-Json -Depth 8
        $shown++
    }
}

# 7. Google News RSS: one location-focused discovery query per candidate region.
# This prints only headline metadata. RSS search results are not verified incident records.
$newsCandidates = @(
    @{ Name = "Chennai/Kamarajar"; Query = '("Chennai" OR "Ennore" OR "Kamarajar") (port OR airport OR road OR highway OR traffic OR disruption OR closure OR flood OR cyclone) when:30d' },
    @{ Name = "Mumbai/JNPA"; Query = '("Mumbai" OR "JNPA" OR "Jawaharlal Nehru Port" OR "Nhava Sheva") (port OR airport OR road OR highway OR traffic OR disruption OR closure OR flood OR cyclone) when:30d' },
    @{ Name = "Visakhapatnam"; Query = '("Visakhapatnam" OR "Vizag") (port OR airport OR road OR highway OR traffic OR disruption OR closure OR flood OR cyclone) when:30d' },
    @{ Name = "Kolkata/Haldia"; Query = '("Kolkata" OR "Haldia") (port OR airport OR road OR highway OR traffic OR disruption OR closure OR flood OR cyclone) when:30d' },
    @{ Name = "Cochin/Kochi"; Query = '("Cochin" OR "Kochi") (port OR airport OR road OR highway OR traffic OR disruption OR closure OR flood OR cyclone) when:30d' }
)

foreach ($candidate in $newsCandidates) {
    if ($script:StopAfterRateLimit) { break }

    $newsUri = New-QueryUri -BaseUri "https://news.google.com/rss/search" -Parameters @{
        q = $candidate.Query
        hl = "en-IN"
        gl = "IN"
        ceid = "IN:en"
    }

    Write-Host ""
    Write-Host ("===== Google News RSS — " + $candidate.Name + " =====") -ForegroundColor Cyan
    Write-Host "Request UTC: $([DateTimeOffset]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ'))"

    try {
        $newsResponse = Invoke-WebRequest -Uri $newsUri -Method Get -Headers @{ "User-Agent" = $script:UserAgent; "Accept" = "application/rss+xml, application/xml, text/xml" } -TimeoutSec $script:RequestTimeoutSec -UseBasicParsing -ErrorAction Stop
        Write-Host "HTTP status: $([int]$newsResponse.StatusCode)"
        Write-Host "Content-Type: $($newsResponse.Headers['Content-Type'])"

        [xml]$newsFeed = [string]$newsResponse.Content
        $newsItems = @($newsFeed.rss.channel.item)
        Write-Host "RSS items returned: $($newsItems.Count)"

        $newsSample = @(
            foreach ($item in ($newsItems | Select-Object -First 5)) {
                $publisher = ""
                if ($null -ne $item.source) { $publisher = [string]$item.source.InnerText }
                [PSCustomObject]@{
                    title = [string]$item.title
                    publisher = $publisher
                    published = [string]$item.pubDate
                    link = [string]$item.link
                }
            }
        )
        $newsSample | ConvertTo-Json -Depth 4
    }
    catch {
        $status = $null
        try {
            if ($null -ne $_.Exception.Response) { $status = [int]$_.Exception.Response.StatusCode }
        } catch {}

        if ($null -ne $status) { Write-Host "HTTP status: $status" }
        Write-Host "RSS request error: $($_.Exception.GetType().FullName): $($_.Exception.Message)"
        if ($status -eq 429) {
            Write-Warning "Google News RSS rate limit received. Stop this script; do not rerun immediately."
            $script:StopAfterRateLimit = $true
        }
    }
}

# 8. AviationWeather: query all five candidate airports in one request per product.
$aviationEndpoints = @(
    @{ Name = "AviationWeather METAR — five candidate airports"; Uri = "https://aviationweather.gov/api/site/metar?ids=VOMM,VABB,VOVZ,VECC,VOCI&format=json" },
    @{ Name = "AviationWeather TAF — five candidate airports"; Uri = "https://aviationweather.gov/api/site/taf?ids=VOMM,VABB,VOVZ,VECC,VOCI&format=json" }
)

foreach ($endpoint in $aviationEndpoints) {
    if ($script:StopAfterRateLimit) { break }
    $aviationResponse = Invoke-ReadOnlyGet -Name $endpoint.Name -Uri $endpoint.Uri
    if ($null -ne $aviationResponse) {
        $records = @(Get-ArrayRecords -Value $aviationResponse)
        if ($records.Count -gt 0) { Show-CompactRecords -Name $endpoint.Name -Records $records -MaxRecords 10 }
        else { $aviationResponse | ConvertTo-Json -Depth 5 }
    }
}

Write-Host ""
Write-Host "Finished UTC: $([DateTimeOffset]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ'))" -ForegroundColor Green
Write-Host "A successful HTTP response is not an integration approval. Open-Meteo coordinates may snap to a model grid; inspect returned coordinates."
Write-Host "Preserve observation/issue time separately from retrieval time; forecasts, warnings, activity counts and closures are different data."
Write-Host "Do not rerun immediately after HTTP 429, and do not share secrets or cookies."
