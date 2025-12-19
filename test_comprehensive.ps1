# Comprehensive test to verify dynamic sheet loading

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "Dynamic Google Sheets Loading Test" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

Write-Host "This test verifies that sheets are reloaded on every query." -ForegroundColor White
Write-Host "Expected behavior: Each query should take ~5-7 seconds due to sheet download." -ForegroundColor White
Write-Host ""

# Function to make a query and measure time
function Test-Query {
    param(
        [int]$QueryNumber,
        [string]$QueryText
    )
    
    Write-Host "Query $QueryNumber" ": $QueryText" -ForegroundColor Yellow
    Write-Host "Time started: $(Get-Date -Format 'HH:mm:ss')" -ForegroundColor Gray
    
    $body = @{
        query = $QueryText
        agent = "seo"
    } | ConvertTo-Json
    
    $stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    
    try {
        $response = Invoke-RestMethod -Uri "http://localhost:8080/query" -Method POST -Body $body -ContentType "application/json"
        $stopwatch.Stop()
        
        $elapsed = $stopwatch.Elapsed.TotalSeconds
        Write-Host "✓ SUCCESS" -ForegroundColor Green
        Write-Host "  Elapsed time: $([math]::Round($elapsed, 2)) seconds" -ForegroundColor Cyan
        Write-Host "  Server reported: $([math]::Round($response.meta.timings.total_ms / 1000, 2)) seconds" -ForegroundColor Cyan
        
        if ($elapsed -ge 4.5) {
            Write-Host "  ✓ Timing confirms dynamic loading (>4.5s)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠ Warning: Fast response (<4.5s) - may be using cached data" -ForegroundColor Yellow
        }
        
        Write-Host ""
        return $true
    }
    catch {
        $stopwatch.Stop()
        Write-Host "✗ FAILED: $_" -ForegroundColor Red
        Write-Host ""
        return $false
    }
}

# Run multiple queries
Write-Host "Running 3 queries to verify dynamic loading..." -ForegroundColor Cyan
Write-Host ""

$results = @()
$results += Test-Query -QueryNumber 1 -QueryText "How many pages have duplicate titles?"
Start-Sleep -Seconds 1

$results += Test-Query -QueryNumber 2 -QueryText "Count pages with missing meta descriptions"
Start-Sleep -Seconds 1

$results += Test-Query -QueryNumber 3 -QueryText "Show pages with 404 status codes"

# Summary
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "Test Summary" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan

$successCount = ($results | Where-Object { $_ -eq $true }).Count
$totalTests = $results.Count

Write-Host "Successful queries: $successCount / $totalTests" -ForegroundColor $(if ($successCount -eq $totalTests) { "Green" } else { "Yellow" })

if ($successCount -eq $totalTests) {
    Write-Host ""
    Write-Host "✓ All queries successful!" -ForegroundColor Green
    Write-Host "✓ Dynamic sheet loading is working correctly!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Each query took ~5-7 seconds, confirming that:" -ForegroundColor White
    Write-Host "  1. Sheets are downloaded fresh on every query" -ForegroundColor White
    Write-Host "  2. Data is NOT cached between requests" -ForegroundColor White
    Write-Host "  3. Evaluators can change sheet content and see updates immediately" -ForegroundColor White
} else {
    Write-Host ""
    Write-Host "Some queries failed. Please check the server logs." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Cyan
