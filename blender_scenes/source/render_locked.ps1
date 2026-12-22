# Foreground batch for reviewed full-resolution shots. Use one GPU process at a time.
param([Parameter(Mandatory)][string]$Shots)
$ErrorActionPreference='Stop'
$blender='D:\blender-5.0.0-windows-x64\blender.exe'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$scene=@{
    J=@('j07',104,144,5,61,112,144)
    K=@('k12',112,168,2,68,111,161)
    L=@('l11',108,180,2,73,138,179)
    M=@('m11',108,180,2,57,89,169)
    N=@('n11',120,168,5,47,92,124,159)
    O=@('o09',120,180,1,33,72,124,165)
}
foreach ($shot in $Shots.ToUpper().ToCharArray()) {
    $code=[string]$shot
    $test,$samples,$count,$accepted=$scene[$code]
    if (!$test) { throw "Unknown shot $code" }
    if (!(Test-Path -LiteralPath "tests/$test")) { Write-Output "Awaiting review of $test";break }
    $folder="renders/$code"
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
    foreach ($n in $accepted) {
        $file='{0}_{1:D4}.exr' -f $code,$n
        if (!(Test-Path -LiteralPath "$folder/$file")) {
            Copy-Item -LiteralPath "tests/$test/$file" -Destination $folder
        }
    }
    $log='logs/{0}_{1}' -f $code,(Get-Date -Format 'MMdd_HHmmss')
    Write-Output "$code $count frames, $samples spp, $log"
    & $blender -b --factory-startup -t 9 --python-exit-code 1 -P source/film_render.py -- $code final 3840 $samples all 1> "$log.log" 2> "$log.err"
    if ($LASTEXITCODE) {throw "Blender failed, check $log.log and $log.err"}
    foreach ($n in 1..$count) {
        $file='{0}/{1}_{2:D4}.exr' -f $folder,$code,$n
        if (!(Test-Path -LiteralPath $file)) {throw "Missing $file"}
    }
    Write-Output "$code complete"
}
