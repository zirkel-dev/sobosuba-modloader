$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$work = Join-Path $root 'work\installer-build'
$stage = Join-Path $work 'stage'
$dist = Join-Path $work 'dist'
$outputs = Join-Path $root 'outputs'
$output = Join-Path $root 'outputs\SoboLoader-Setup.exe'

New-Item -ItemType Directory -Force -Path $work, $stage, $dist, $outputs | Out-Null
Remove-Item -LiteralPath $stage, $dist -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $stage, $dist | Out-Null

python (Join-Path $PSScriptRoot 'build_mod_package.py')
if ($LASTEXITCODE -ne 0) { throw 'Failed to build the in-game mod ZIP.' }

python -m PyInstaller --noconfirm --clean --onefile --windowed --name SoboLoader `
    --distpath $dist --workpath (Join-Path $work 'pyinstaller') --specpath $work `
    (Join-Path $root 'sobosuba_mod_manager.py')

Copy-Item -LiteralPath (Join-Path $dist 'SoboLoader.exe') -Destination (Join-Path $stage 'SoboLoader.exe')
Copy-Item -LiteralPath (Join-Path $root 'outputs\SoboLoader-0.2.0.zip') -Destination (Join-Path $stage 'SoboLoader-0.2.0.zip')
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $csc)) { throw '.NET Framework C# compiler is not available.' }
$managerResource = Join-Path $stage 'SoboLoader.exe'
$modResource = Join-Path $stage 'SoboLoader-0.2.0.zip'
$source = Join-Path $PSScriptRoot 'Setup.cs'
Remove-Item -LiteralPath $output -Force -ErrorAction SilentlyContinue
& $csc /nologo /target:winexe /out:$output /reference:System.Windows.Forms.dll `
    "/resource:$managerResource,SoboLoaderExe" "/resource:$modResource,SoboLoaderModPackage" $source
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $output)) {
    throw "C# compilation failed to create the setup executable (exit code $LASTEXITCODE)."
}
Write-Output "Created $output"

