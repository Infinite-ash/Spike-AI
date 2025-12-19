# Test script to verify dynamic sheet loading

Write-Host "Testing dynamic Google Sheets loading..." -ForegroundColor Cyan
Write-Host ""

# Test Query 1
Write-Host "Query 1: Testing SEO agent..." -ForegroundColor Yellow
$body1 = @{
    query = "How many pages have duplicate titles?"
    agent = "seo"
} | ConvertTo-Json

try {
    $response1 = Invoke-RestMethod -Uri "http://localhost:8080/query" -Method POST -Body $body1 -ContentType "application/json"
    Write-Host "✓ Query 1 successful!" -ForegroundColor Green
    Write-Host "Response: $($response1 | ConvertTo-Json -Depth 3)" -ForegroundColor Gray
} catch {
    Write-Host "✗ Query 1 failed: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "Waiting 2 seconds before next query..." -ForegroundColor Cyan
Start-Sleep -Seconds 2

# Test Query 2
Write-Host "Query 2: Testing dynamic reload..." -ForegroundColor Yellow
$body2 = @{
    query = "List all pages with missing meta descriptions"
    agent = "seo"
} | ConvertTo-Json

try {
    $response2 = Invoke-RestMethod -Uri "http://localhost:8080/query" -Method POST -Body $body2 -ContentType "application/json"
    Write-Host "✓ Query 2 successful!" -ForegroundColor Green
    Write-Host "Response: $($response2 | ConvertTo-Json -Depth 3)" -ForegroundColor Gray
} catch {
    Write-Host "✗ Query 2 failed: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "Dynamic loading test complete!" -ForegroundColor Cyan
Write-Host "Check server logs for 'reloading_sheets=True' messages" -ForegroundColor Yellow
