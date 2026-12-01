param(
    [string]$SkillsDirectory = (Join-Path $env:USERPROFILE '.codex\skills')
)

$ErrorActionPreference = 'Stop'
$bundleRoot = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$skillPath = Join-Path $SkillsDirectory 'video-studio-local'
if (-not (Test-Path -LiteralPath (Join-Path $bundleRoot 'SKILL.md'))) {
    throw "技能入口不存在：$bundleRoot"
}

New-Item -ItemType Directory -Path $SkillsDirectory -Force | Out-Null
if (Test-Path -LiteralPath $skillPath) {
    throw "目标已存在，未覆盖：$skillPath"
}
New-Item -ItemType Junction -Path $skillPath -Target $bundleRoot | Out-Null
Write-Output "已启用 video-studio-local：$skillPath -> $bundleRoot"
