$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$snapshotDir = Join-Path $root 'RESEARCH\snapshots'
New-Item -ItemType Directory -Force -Path $snapshotDir | Out-Null

$official = @{
  'llms.txt' = 'https://core.telegram.org/llms.txt'
  'bot-api.md' = 'https://core.telegram.org/bots/api.md'
  'bot-api-types.md' = 'https://core.telegram.org/bots/api/types.md'
  'bot-api-changelog.md' = 'https://core.telegram.org/bots/api-changelog.md'
  'serverless.html' = 'https://core.telegram.org/bots/serverless'
  'schema.json' = 'https://core.telegram.org/schema/json'
}

foreach ($item in $official.GetEnumerator()) {
  Invoke-WebRequest -Uri $item.Value -UseBasicParsing -TimeoutSec 60 -OutFile (Join-Path $snapshotDir $item.Key)
}

python scripts/generate_bot_api_matrix.py
python scripts/collect_library_metadata.py
Write-Host 'Research refresh complete.'
