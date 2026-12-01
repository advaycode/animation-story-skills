# Rebuilds the hand-off package (Claude Code plugin + kit + setup + research) and zips it.
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\BUILD_PACKAGE.ps1
# Run it again after any kit or skill change so the partner's copy (and your own plugin) stays identical.
$ErrorActionPreference = 'Stop'
$kit = $PSScriptRoot
$cc = 'C:\Users\<user>\OneDrive\Desktop\Content Creation'
$pkg = Join-Path $cc 'shorts-studio'
$skills = Join-Path $pkg 'plugins\shorts-studio\skills'

# 1. skills written for the package live in $skills already; copy in the research skills from ~/.claude/skills
foreach ($s in 'shorts-hooks-and-story', 'shorts-style-library') {
  robocopy (Join-Path $env:USERPROFILE ".claude\skills\$s") (Join-Path $skills $s) /E /NFL /NDL /NJH /NJS | Out-Null
}

# 2. the kit itself (code, run scripts, series generators, story files) - no renders, no models, no per-PC config
$dst = Join-Path $pkg 'kit'
if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
robocopy $kit $dst /E /XD work out __pycache__ /XF config.json *.pyc /NFL /NDL /NJH /NJS | Out-Null
Get-ChildItem (Join-Path $dst 'shorts') -Directory | ForEach-Object { $w = Join-Path $_.FullName 'work'; if (Test-Path $w) { Remove-Item $w -Recurse -Force } }
Copy-Item (Join-Path $kit 'config.json') (Join-Path $dst 'config.example.json')

# 3. research the skills point to
$r = Join-Path $pkg 'research'
New-Item -ItemType Directory -Force $r | Out-Null
foreach ($f in 'research\SAVED_REELS_STYLES.md', 'reports\Local AI models for animated Shorts.md', 'DOOMSDAY_RECAP_RESEARCH.md', 'SHORTS_PLAN_AND_TRENDS.md') {
  if (Test-Path (Join-Path $cc $f)) { Copy-Item (Join-Path $cc $f) $r -Force }
}

# 4. zip
$zip = Join-Path $cc ('shorts-studio_{0}.zip' -f (Get-Date -Format yyyy-MM-dd))
if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path (Join-Path $pkg '*') -DestinationPath $zip
Write-Host "package -> $pkg"
Write-Host "zip     -> $zip  ($([math]::Round((Get-Item $zip).Length / 1MB, 1)) MB)"
