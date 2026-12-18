param(
    [Parameter(Mandatory=$true)]
    [string]$TargetOrg
)

$ErrorActionPreference = "Stop"
$sf = "C:\Salesforce\sf\bin\sf.cmd"
if (-not (Get-Command $sf -ErrorAction SilentlyContinue)) {
    $sf = "sf"
}

$allottedField = "force-app\main\default\objects\Hostel_Request__c\fields\Allotted_Room__c.field-meta.xml"
$originalContent = Get-Content $allottedField -Raw

Write-Host "==> Pass 1: Temporarily removing LookupFilter on Allotted_Room__c for alphabetical field creation order..." -ForegroundColor Cyan
$stripped = $originalContent -replace '(?s)\s*<lookupFilter>.*?</lookupFilter>', ''
Set-Content -Path $allottedField -Value $stripped -NoNewline

try {
    & $sf project deploy start --source-dir force-app --target-org $TargetOrg --wait 20
    if ($LASTEXITCODE -ne 0) { throw "Pass 1 deploy failed." }

    Write-Host "==> Pass 2: Restoring LookupFilter on Allotted_Room__c and deploying..." -ForegroundColor Cyan
    Set-Content -Path $allottedField -Value $originalContent -NoNewline
    & $sf project deploy start --source-dir $allottedField --target-org $TargetOrg --wait 10
    if ($LASTEXITCODE -ne 0) { throw "Pass 2 lookupFilter deploy failed." }

    Write-Host "==> Assigning Hostel_Admin_Full_Access Permission Set..." -ForegroundColor Cyan
    & $sf org assign permset --name Hostel_Admin_Full_Access --target-org $TargetOrg
}
finally {
    Set-Content -Path $allottedField -Value $originalContent -NoNewline
}

Write-Host "==> Deployment to $TargetOrg completed cleanly!" -ForegroundColor Green
