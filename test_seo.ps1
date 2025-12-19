#!/usr/bin/env pwsh
# SEO Agent Test Runner
# Usage: .\test_seo.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   SEO AGENT TEST SUITE" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Set Python path
$env:PYTHONPATH = "."

# Run the test suite
& .\.venv\Scripts\python.exe tests\seo_test_suite.py

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   Test Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
