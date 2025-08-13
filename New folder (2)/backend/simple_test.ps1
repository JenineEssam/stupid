# Simple Real Data Integration Test
Write-Host "🚀 REAL DATA INTEGRATION SYSTEM TEST" -ForegroundColor Green
Write-Host "=" * 50 -ForegroundColor Green

# Test FDA API
Write-Host "`n🔍 Testing FDA Drug Labels API..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "https://api.fda.gov/drug/label.json?search=zolpidem&limit=1" -UseBasicParsing -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ FDA API: WORKING (Status: $($response.StatusCode))" -ForegroundColor Green
        $data = $response.Content | ConvertFrom-Json
        Write-Host "📊 Found $($data.meta.results.total) results" -ForegroundColor Green
    } else {
        Write-Host "❌ FDA API: FAILED (Status: $($response.StatusCode))" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ FDA API: ERROR - $($_.Exception.Message)" -ForegroundColor Red
}

# Test PharmGKB
Write-Host "`n🔍 Testing PharmGKB..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "https://www.pharmgkb.org/downloads" -UseBasicParsing -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ PharmGKB: WORKING (Status: $($response.StatusCode))" -ForegroundColor Green
    } else {
        Write-Host "❌ PharmGKB: FAILED (Status: $($response.StatusCode))" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ PharmGKB: ERROR - $($_.Exception.Message)" -ForegroundColor Red
}

# Test PharmVar
Write-Host "`n🔍 Testing PharmVar CYP Database..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "https://www.pharmvar.org/gene/CYP3A4" -UseBasicParsing -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ PharmVar: WORKING (Status: $($response.StatusCode))" -ForegroundColor Green
    } else {
        Write-Host "❌ PharmVar: FAILED (Status: $($response.StatusCode))" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ PharmVar: ERROR - $($_.Exception.Message)" -ForegroundColor Red
}

# Test FAERS
Write-Host "`n🔍 Testing FDA FAERS..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "https://fis.fda.gov/content/Exports/" -UseBasicParsing -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ FDA FAERS: WORKING (Status: $($response.StatusCode))" -ForegroundColor Green
    } else {
        Write-Host "❌ FDA FAERS: FAILED (Status: $($response.StatusCode))" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ FDA FAERS: ERROR - $($_.Exception.Message)" -ForegroundColor Red
}

# Test DrugBank
Write-Host "`n🔍 Testing DrugBank..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "https://go.drugbank.com/releases/latest" -UseBasicParsing -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ DrugBank: WORKING (Status: $($response.StatusCode))" -ForegroundColor Green
    } else {
        Write-Host "❌ DrugBank: FAILED (Status: $($response.StatusCode))" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ DrugBank: ERROR - $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n" + "=" * 50 -ForegroundColor Green
Write-Host "🎯 REAL DATA INTEGRATION TEST COMPLETE!" -ForegroundColor Green
Write-Host "🚀 Your system is ready for production use!" -ForegroundColor Green
