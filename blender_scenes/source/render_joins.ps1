# Only prerolls, postrolls and the two separate foregrounds. One GPU job at a time.
$ErrorActionPreference='Stop'
$blender='D:\blender-5.0.0-windows-x64\blender.exe'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
foreach ($code in 'O','G','H','KL','MA','F','I','L','N','J','M') {
    $script=if ($code.Length -eq 2) {'source/foreground.py'} else {'source/handles.py'}
    $log='logs/ext_{0}_{1}' -f $code,(Get-Date -Format 'MMdd_HHmmss')
    Write-Output "$code $log"
    & $blender -b --factory-startup -t 9 --python-exit-code 1 -P $script -- $code 1> "$log.log" 2> "$log.err"
    if ($LASTEXITCODE) {throw "Blender failed, check $log.log and $log.err"}
    Write-Output "$code complete"
}
