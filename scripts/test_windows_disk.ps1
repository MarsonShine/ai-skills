# Load functions only. No host scan, application interaction or cleanup.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$script = Join-Path $PSScriptRoot '../skills/windows-reclaim-disk-space/scripts/collect_windows_disk.ps1'
$ast = [System.Management.Automation.Language.Parser]::ParseFile($script, [ref]$null, [ref]$null)
foreach ($statement in $ast.EndBlock.Statements) {
    if ($statement -is [System.Management.Automation.Language.FunctionDefinitionAst]) {
        . ([scriptblock]::Create($statement.Extent.Text))
    }
}

$scanWarnings = [System.Collections.Generic.List[string]]::new()
$profileRoot = $PSScriptRoot
$driveRoot = [IO.Path]::GetPathRoot($PSScriptRoot)
function robocopy.exe {
    $global:LASTEXITCODE = $exit
    $sample
}
$exit = 0
$sample = 'Bytes : 0'
$zero = Measure-PathUsage 'zero' $PSScriptRoot
if ($zero.status -ne 'complete' -or $zero.bytes -ne 0) { throw 'Measured zero not preserved' }
$sample = 'NonEnglish : 12000'
$unknown = Measure-PathUsage 'unknown' $PSScriptRoot
if ($unknown.status -ne 'unparsed' -or $null -ne $unknown.bytes) { throw 'Unparsed totals are unknown' }
$exit = 8
$denied = Measure-PathUsage 'denied' $PSScriptRoot
if ($denied.status -ne 'inaccessible' -or $null -ne $denied.bytes) { throw 'Unreadable totals are unknown' }
$sample = 'Bytes : 600'
$partial = Measure-PathUsage 'partial' $PSScriptRoot
if ($partial.status -ne 'partial' -or $partial.bytes -ne 600) { throw 'Partial count missing' }

function Test-Path { $true }
function Get-Content { '{"ok":true,"unknown":true,"denied":true}' }
function Measure-PathUsage {
    param($Id, $Path)
    switch (Split-Path $Path -Leaf) {
        'ok' { [pscustomobject]@{bytes=100; status='complete'} }
        'unknown' { $unknown }
        'denied' { $denied }
    }
}
$summary = Get-VscodeObsoleteExtensions
if ($summary.status -ne 'partial' -or $summary.totalBytes -ne 100) { throw 'Incomplete child hidden' }
if ($IsWindows) {
    $driveRoot = 'D:\'
    if ((Test-TargetDrive 'C:\profile\cache') -or -not (Test-TargetDrive 'D:\profile\cache')) {
        throw 'Cross-volume targets included'
    }
}
Write-Output 'Disk scan simulations passed'
