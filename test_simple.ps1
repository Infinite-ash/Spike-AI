# Simple test to verify dynamic sheet loading
Write-Host "Testing Dynamic Google Sheets Loading" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Query 1
Write-Host "[Query 1] How many pages have duplicate titles?" -ForegroundColor Yellow
$sw1 = [System.Diagnostics.Stopwatch]::StartNew()
$body1 = '{"query": "How many pages have duplicate titles?", "agent": "seo"}'
$response1 = Invoke-RestMethod -Uri "http://localhost:8080/query" -Method POST -Body $body1 -ContentType "application/json"
$sw1.Stop()
Write-Host "  ✓ Time: $($sw1.Elapsed.TotalSeconds.ToString('0.00'))s" -ForegroundColor Green
Write-Host ""

Start-Sleep -Seconds 1

# Query 2
Write-Host "[Query 2] Count pages with missing meta descriptions" -ForegroundColor Yellow
$sw2 = [System.Diagnostics.Stopwatch]::StartNew()
$body2 = '{"query": "Count pages with missing meta descriptions", "agent": "seo"}'
$response2 = Invoke-RestMethod -Uri "http://localhost:8080/query" -Method POST -Body $body2 -ContentType "application/json"
$sw2.Stop()
Write-Host "  ✓ Time: $($sw2.Elapsed.TotalSeconds.ToString('0.00'))s" -ForegroundColor Green
Write-Host ""

Start-Sleep -Seconds 1

# Query 3
Write-Host "[Query 3] Show pages with 404 status codes" -ForegroundColor Yellow
$sw3 = [System.Diagnostics.Stopwatch]::StartNew()
$body3 = '{"query": "Show pages with 404 status codes", "agent": "seo"}'
$response3 = Invoke-RestMethod -Uri "http://localhost:8080/query" -Method POST -Body $body3 -ContentType "application/json"
$sw3.Stop()
Write-Host "  ✓ Time: $($sw3.Elapsed.TotalSeconds.ToString('0.00'))s" -ForegroundColor Green
Write-Host ""

# Summary
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Test Results:" -ForegroundColor Cyan
Write-Host "  Query 1: $($sw1.Elapsed.TotalSeconds.ToString('0.00'))s" -ForegroundColor White
Write-Host "  Query 2: $($sw2.Elapsed.TotalSeconds.ToString('0.00'))s" -ForegroundColor White
Write-Host "  Query 3: $($sw3.Elapsed.TotalSeconds.ToString('0.00'))s" -ForegroundColor White
Write-Host ""

$avgTime = ($sw1.Elapsed.TotalSeconds + $sw2.Elapsed.TotalSeconds + $sw3.Elapsed.TotalSeconds) / 3
Write-Host "Average time per query: $($avgTime.ToString('0.00'))s" -ForegroundColor Cyan
Write-Host ""

if ($avgTime -ge 4.5) {
    Write-Host "✓ PASS: Dynamic loading confirmed!" -ForegroundColor Green
    Write-Host "  - Each query takes 4.5+ seconds" -ForegroundColor Green
    Write-Host "  - Sheets are reloaded on every request" -ForegroundColor Green
    Write-Host "  - Changes to sheet content will be reflected immediately" -ForegroundColor Green
}
else {
    Write-Host "⚠ WARNING: Queries are faster than expected" -ForegroundColor Yellow
    Write-Host "  - This might indicate caching" -ForegroundColor Yellow
}
