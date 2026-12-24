# Bootstrap using Windows inbox tar and PowerShell. No policy changes.
$ErrorActionPreference = 'Stop'
$arguments = $args
if ($arguments.Count -eq 0 -or $arguments[0] -notin 'setup','doctor','run') {
    throw 'Usage  .\tools\workshop.ps1 setup | doctor | run script [args...]'
}
if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or
    ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -and $env:PROCESSOR_ARCHITEW6432 -ne 'AMD64')) {
    throw 'This package needs Windows x64.'
}
Push-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
try {
    $key = (Get-FileHash -LiteralPath tools/lite/manifest.json -Algorithm SHA256).Hash.Substring(0,12).ToLowerInvariant()
    $base = if ($env:AICOOKIE_WORKSHOP_HOME) { $env:AICOOKIE_WORKSHOP_HOME } else { Join-Path $env:LOCALAPPDATA 'AIC' }
    if ($base -notmatch '^[a-zA-Z]:[\\/]') { throw 'Use an absolute local path for AICOOKIE_WORKSHOP_HOME.' }
    if ($base -match '[^!-~]' -or $base.Length -gt 64) {
        throw 'Use a short writable folder outside this project. Example for this session, $env:AICOOKIE_WORKSHOP_HOME = "D:\AIC"'
    }
    $kit = Join-Path $base $key
    $py = Join-Path $kit 'python\python.exe'
    if (!(Test-Path -LiteralPath $py -PathType Leaf)) {
        if ($arguments[0] -ne 'setup') { throw 'Run .\tools\workshop.ps1 setup first.' }
        $src = 'sdk\lite\payload\python-windows-x64.tar.gz'
        if (!(Test-Path -LiteralPath $src -PathType Leaf)) { throw "Missing $src. Get the windows-x64 workshop ZIP from your host." }
        $hash = '71ffdf290e0483f0881e02518ecb9cedb449807856ae7dc76aa630e5acd00919'
        if ((Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash -ne $hash) { throw "SHA256 mismatch $src" }
        $tmp = Join-Path $base ([guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Path $tmp -Force | Out-Null
        try {
            & "$env:SystemRoot\System32\tar.exe" -xzf $src -C $tmp
            if ($LASTEXITCODE -or !(Test-Path -LiteralPath "$tmp\python\python.exe")) { throw 'Python extraction failed.' }
            [System.IO.Directory]::Move($tmp, $kit)
        } finally {
            if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Recurse -Force }
        }
    }
    & $py -I -B -X utf8 tools/lite/workshop.py $kit @arguments
    $result = $LASTEXITCODE
} finally { Pop-Location }
exit $result
