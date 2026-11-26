param(
  [Parameter(Mandatory=$true)][int]$Port,
  [Parameter(Mandatory=$true)][string]$Root
)
$python = Join-Path $Root '.venv\Scripts\python.exe'
$pidFile = Join-Path $Root 'run\studio.pid'
$proc = Start-Process -FilePath $python -ArgumentList @('tools/serve.py', "$Port") -WorkingDirectory $Root -WindowStyle Hidden -PassThru
Set-Content -Path $pidFile -Value $proc.Id -Encoding ascii
Write-Output $proc.Id
