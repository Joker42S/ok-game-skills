# One authorized ok-script input per process. No persistent elevated listener.
[CmdletBinding(DefaultParameterSetName='Navigation')]
param(
    [Parameter(Mandatory,ParameterSetName='Navigation')]
    [ValidatePattern('^[a-z][a-z-]*$')][string]$Action,
    [Parameter(Mandatory,ParameterSetName='Observed')]
    [ValidatePattern('^runs/[a-zA-Z0-9_.-]+/[0-9-]+/[a-zA-Z0-9_.-]+/evidence/[a-zA-Z0-9_-]+\.png$')]
    [string]$Source,
    [Parameter(Mandatory,ParameterSetName='Observed')][int[]]$Points
)
$ErrorActionPreference = 'Stop'
$python = (Resolve-Path "$PSScriptRoot/../../../.venv/Scripts/python.exe").Path
$script = (Resolve-Path "$PSScriptRoot/czn.py").Path
$arguments = @('-I', ('"' + $script + '"'))
if ($Action) {
    $arguments += @('navigate', $Action)
} else {
    $arguments += @('interact', $Source) + $Points
}
$child = Start-Process -FilePath $python -ArgumentList $arguments -Verb RunAs -WindowStyle Hidden -Wait -PassThru
if ($child.ExitCode -ne 0) {
    throw 'Input outcome unknown. Inspect a new frame before any further action.'
}
