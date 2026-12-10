$ErrorActionPreference = 'Stop'
$project = 'G:\Projects\Email_Automate'
$python = 'G:\Projects\KGF\Scripts\python.exe'
Set-Location -LiteralPath $project
$output = & $python manage.py sync_mail 2>&1
$code = $LASTEXITCODE
$stamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
if ($code -eq 0) {
    $summary = ($output | Where-Object { $_ -match '^Classified \d+ email\(s\) in this batch\.$' } | Select-Object -Last 1)
    if (-not $summary) { $summary = 'Sync completed.' }
    Add-Content -LiteralPath (Join-Path $project 'sync_mail.log') -Value "[$stamp] $summary"
} else {
    Add-Content -LiteralPath (Join-Path $project 'sync_mail.log') -Value "[$stamp] Sync failed (exit $code)."
}
exit $code
