# Workshop Preview v0.5.0 + M1 v0.6.0 on Windows x64.
# Windows PowerShell 5.1 or PowerShell 7. Only setup and bin can fetch release assets.
$ErrorActionPreference = 'Stop'
$forward = @($args)
if ($forward.Count -eq 0) { $forward = @('setup') }
$action = $forward[0]
if ($action -cnotin 'setup','doctor','run','bin' -or
    ($action -in 'setup','doctor' -and $forward.Count -ne 1) -or
    ($action -eq 'bin' -and ($forward.Count -ne 4 -or $forward[2] -cne '--hardware')) -or
    ($action -eq 'run' -and $forward.Count -lt 2)) {
    throw 'Use .\start.ps1 [setup | doctor | run script.py [args...] | bin ideas/my-play.c --hardware <id>]'
}
if ($action -eq 'bin' -and $forward[3] -cnotin 'm1-110-tn','m1-120-tn','m1-120-ips','m1-121-ips') {
    throw 'Unknown --hardware. Verify board, panel, layout and Launcher. Both TN and IPS exist on 1.2.0.'
}
if ($PSVersionTable.PSVersion -lt [version]'5.1' -or [Environment]::OSVersion.Platform -ne 'Win32NT' -or
    $env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64' -or
    ![Environment]::Is64BitProcess -or !(Test-Path -LiteralPath "$env:SystemRoot\System32\tar.exe" -PathType Leaf)) {
    throw 'Use 64-bit PowerShell 5.1 or newer on Windows x64 with Windows tar.exe. Ask the host for other systems.'
}

$activity = [IO.Path]::GetFullPath($PSScriptRoot)
$workshop = Join-Path $activity 'AICookie-Workshop'
$cache = Join-Path $activity '.aicookie'
$asset = 'AICookie-Workshop-v0.2.0-windows-x64.zip'
$url = "https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.2.0/$asset"
$expected = 'fd7840fe789ba8d4e260614e51f0ec79b70a0fa3ce9b47934411c527bf0e8e43'
$marker = '.workshop-verified'
$hint = 'Use a short, writable local folder such as D:\AIC. Use English letters, digits, dots, underscores or hyphens. Keep existing work separate.'
if ($activity -notmatch '^[A-Za-z]:\\[A-Za-z0-9_.-]+(\\[A-Za-z0-9_.-]+)*$' -or $cache.Length -gt 64 -or
    $activity -eq $env:USERPROFILE -or (Test-Path -LiteralPath (Join-Path $activity 'tools\lite\manifest.json')) -or
    [IO.DriveInfo]::new($activity.Substring(0,3)).DriveType -notin 'Fixed','Removable') {
    throw $hint
}

function Assert-WorkshopPath([string]$Path) {
    # Fail closed on access errors and junctions, including parents of the activity.
    $current = [IO.Path]::GetFullPath($Path)
    while ($current) {
        try {
            if ([IO.File]::GetAttributes($current) -band [IO.FileAttributes]::ReparsePoint) {
                throw "Links and junctions are not supported at $current. $hint"
            }
        } catch [IO.FileNotFoundException] {
            # The leaf may be created later.
        } catch [IO.DirectoryNotFoundException] {
            # A parent may be created later.
        }
        $current = [IO.Path]::GetDirectoryName($current)
    }
}

function Assert-WorkshopOwner([string]$Folder) {
    $tag = if ($Folder -eq $cache) { Join-Path $Folder '.workshop-home' } else { Join-Path $Folder $marker }
    Assert-WorkshopPath $tag
    if (![IO.File]::Exists($tag) -or [IO.File]::ReadAllText($tag).Trim() -cne $expected) {
        throw "Unrecognized folder $Folder. Nothing will be replaced. $hint"
    }
}

function Assert-WorkshopFiles([string]$Folder) {
    $pinned = @{
        'tools\workshop.ps1' = '370ca04fd44fa62e5e1eef80f313a4e49854601a6be537a5bcb9a97eb527fdb1'
        'tools\lite\workshop.py' = '13623cf7dcbf91ce729b7822c9b2b71611fdb069a42197b5fdefed9033db67b3'
        'tools\lite\manifest.json' = '09967576cc9192910e36d77eda0b8f954e3c801b19f7a088b4ff4e5954149877'
        'tools\idf_env.py' = '574fdd0ee9c6385fa10e870c04807392b5e9b50760d3ff46e3df05daf4fc407e'
        'tools\verify_firmware.py' = 'b477ef0f78a05c765660306dfb5bdbf903f93e5715bec688c51086296e62b67e'
        'tools\creator.py' = 'e29c7d782e9e1e608f87940a6802c8e9cdb45ab208c754c9cf4f415ccb1b683f'
        'tools\host_cc.py' = 'b2badc89e1223e1f465ed688ba5440732bb3a62acdf7a87ca6a8751f1b244f20'
        'workbuddy.py' = 'b0fd2b220f157c27e1f19be9de0c4e588b3f8a9599e6d580a477ad8a8e87b7bf'
        'project.json' = '9ec399a170347754ea5d1f705019727a6dee835df48aa4f0f448549581dbee27'
        'iterations\VERSION' = '1f930dd1f133c1f97a94fe3acb8db34372cf4c01ffdb2b3ff4ca72f9494121e9'
    }
    foreach ($relative in $pinned.Keys) {
        $file = Join-Path $Folder $relative
        Assert-WorkshopPath $file
        if (![IO.File]::Exists($file) -or (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $pinned[$relative]) {
            throw "Workshop v0.2.0 file missing or changed at $file. Back up your ideas and use a new activity folder."
        }
    }
    Assert-WorkshopPath (Join-Path $Folder 'ideas')
    Assert-WorkshopPath (Join-Path $Folder 'sdk\lite\payload')
}

function Receive-WorkshopZip([string]$Destination, [string]$Name, [string]$Address) {
    Write-Host "Downloading $Name from GitHub. To stay offline, put the complete ZIP next to start.ps1."
    $curl = Join-Path $env:SystemRoot 'System32\curl.exe'
    if (Test-Path -LiteralPath $curl -PathType Leaf) {
        & $curl -q -fLsS --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 1800 --retry 2 -o $Destination $Address
        if ($LASTEXITCODE -eq 0) { return }
    }
    throw "Download unavailable. Ask the host for $Name, put it next to start.ps1 and retry."
}

function Expand-WorkshopZip([string]$Scratch, [string]$Name, [string]$Address, [string]$Digest, [long]$Size = 0) {
    $zip = Join-Path $activity $Name
    Assert-WorkshopPath $zip
    if (!(Test-Path -LiteralPath $zip)) {
        $zip = Join-Path $Scratch $Name
        Receive-WorkshopZip $zip $Name $Address
    } else {
        Write-Host "Using the local $Name"
    }
    Assert-WorkshopPath $zip
    # Hold the verified file open without write/delete sharing through extraction.
    $stream = [IO.File]::OpenRead($zip)
    try {
        if (($Size -gt 0 -and $stream.Length -ne $Size) -or (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash -ne $Digest) {
            throw "Invalid ZIP size or SHA-256. Ask the host for the complete $Name. No existing ZIP was changed."
        }
        Write-Host "Verified $Name. Extracting to the activity folder."
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        [IO.Compression.ZipFile]::ExtractToDirectory($zip, (Join-Path $Scratch 'content'))
    } finally {
        $stream.Dispose()
    }
}

function Install-WorkshopProject {
    $scratch = Join-Path $activity ('.install-' + [guid]::NewGuid().ToString('N'))
    New-Item -Path $scratch -ItemType Directory | Out-Null
    try {
        Expand-WorkshopZip $scratch $asset $url $expected 239295055
        $staged = Join-Path $scratch 'content\AICookie-Workshop'
        Assert-WorkshopFiles $staged
        [IO.File]::WriteAllText((Join-Path $staged $marker), $expected)
        # Directory.Move fails rather than merging with an existing project.
        [IO.Directory]::Move($staged, $workshop)
    } finally {
        Assert-WorkshopPath $scratch
        [IO.Directory]::Delete($scratch, $true)
    }
}

function Assert-M1Tree([IO.DirectoryInfo]$Folder) {
    foreach ($entry in $Folder.EnumerateFileSystemInfos()) {
        if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "M1 module contains a link or junction at $($entry.FullName). No files were replaced."
        }
        if ($entry -is [IO.DirectoryInfo]) { Assert-M1Tree $entry }
    }
}

function Assert-M1Module([string]$Folder) {
    Assert-WorkshopPath $Folder
    if (![IO.Directory]::Exists($Folder)) { throw "Missing M1 module folder at $Folder." }
    Assert-M1Tree ([IO.DirectoryInfo]::new($Folder))
    $checks = @{
        'tools\workshop_bin.py' = 'e3eaf24cd59d6d6010cae3c86594f67f001c9ef61afe739b653001c629dcfdc7'
        'module.json' = '1a97b1c595ba7ce70b58449f8305a01f66d701f016cbbe1195e6be889c4d8890'
    }
    foreach ($relative in $checks.Keys) {
        $file = Join-Path $Folder $relative
        Assert-WorkshopPath $file
        if (![IO.File]::Exists($file) -or (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $checks[$relative]) {
            throw "Missing or changed M1 v0.6.0 file at $file. Nothing will be replaced."
        }
    }
}

function Initialize-M1Module {
    $target = Join-Path $workshop 'm1-v0.6.0'
    Assert-WorkshopPath $target
    if (!(Test-Path -LiteralPath $target)) {
        $scratch = Join-Path $activity ('.m1-' + [guid]::NewGuid().ToString('N'))
        New-Item -Path $scratch -ItemType Directory | Out-Null
        try {
            $address = 'https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.6.0/AICookie-M1-v0.6.0.zip'
            Expand-WorkshopZip $scratch 'AICookie-M1-v0.6.0.zip' $address '40a792fd2867fd11d9290fde55ff0d52b72f7875be4781f0efaa9c926d15a7d0'
            $staged = Join-Path $scratch 'content'
            Assert-M1Module $staged
            [IO.Directory]::Move($staged, $target)
        } finally {
            Assert-WorkshopPath $scratch
            [IO.Directory]::Delete($scratch, $true)
        }
    }
    Assert-M1Module $target
    Write-Host 'Verified M1 v0.6.0. Building a local app BIN for M1 V1.1 only. No device will be flashed.'
}

Assert-WorkshopPath $PSCommandPath
Assert-WorkshopPath $workshop
Assert-WorkshopPath $cache
$guide = Join-Path $activity 'AGENTS.md'
$ideas = Join-Path $workshop 'ideas'
$tempPath = Join-Path $cache 'tmp'
$builds = Join-Path $activity 'builds'
$cachePath = Join-Path $cache 'cache'
foreach ($candidate in @($guide, $tempPath, $builds, $cachePath)) { Assert-WorkshopPath $candidate }
if (Test-Path -LiteralPath $cache) { Assert-WorkshopOwner $cache }
if (Test-Path -LiteralPath $workshop) {
    Assert-WorkshopOwner $workshop
    Assert-WorkshopFiles $workshop
    Write-Host "Reusing AICookie Workshop v0.2.0 at $workshop"
} elseif ($action -eq 'setup') {
    Install-WorkshopProject
} else {
    throw 'No verified workshop in this folder. Run .\start.ps1 setup first.'
}

if ($action -eq 'setup') {
    if (!(Test-Path -LiteralPath $cache)) {
        New-Item -Path $cache -ItemType Directory | Out-Null
        [IO.File]::WriteAllText((Join-Path $cache '.workshop-home'), $expected)
    }
    [IO.Directory]::CreateDirectory($tempPath) | Out-Null
    [IO.Directory]::CreateDirectory($ideas) | Out-Null
    Write-Host "Activity: $activity"
    Write-Host "Local tools: $cache"
    Write-Host "Projects: $ideas"
    if (!(Test-Path -LiteralPath $guide)) {
        $instructions = @'
# AICookie Workshop for WorkBuddy
Always work from this activity root. Read AICookie-Workshop/AGENTS.md for project context.
Always use & .\start.ps1 run tools/creator.py ... or & .\start.ps1 run workbuddy.py ... from here.
Never invoke the internal scripts directly or call global Python. Check with & .\start.ps1 doctor.
Projects live in AICookie-Workshop/ideas/. Pass paths relative to AICookie-Workshop, e.g. ideas/my-play.c.
List existing work with & .\start.ps1 run tools/creator.py list before creating a new file.
Check the requested file with & .\start.ps1 run tools/creator.py check ideas/my-play.c or test if it has cases.
Preview with & .\start.ps1 run workbuddy.py ideas/my-play.c, using the actual URL printed by this process.
Check services with & .\start.ps1 run tools/creator.py capabilities. Services are for desktop preview only.
For a BIN, verify board, panel, layout and Launcher. Both TN and IPS exist on 1.2.0. Use & .\start.ps1 bin ideas/my-play.c --hardware <id>.
For a play.c error, use the first reported line to fix a copy and retest. Keep compiler checks enabled.
The BIN is a local app for M1 V1.1 only. Do not flash it. Resume existing work and keep it local.
'@
        $writer = [IO.File]::Open($guide, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
        try {
            $bytes = [Text.Encoding]::UTF8.GetBytes($instructions)
            $writer.Write($bytes, 0, $bytes.Length)
        } finally { $writer.Dispose() }
    }
}

if (!(Test-Path -LiteralPath $tempPath -PathType Container)) { throw 'Run .\start.ps1 setup first.' }
Assert-WorkshopOwner $cache
Assert-WorkshopPath (Join-Path $cache '09967576cc91\python\python.exe')
function Initialize-WorkshopPython {
    # The pinned v0.2.0 kit has python.exe at its root. ESP-IDF also runs Scripts\python.exe.
    $kit = Join-Path $cache '09967576cc91'
    Assert-WorkshopPath $kit
    if ($action -eq 'setup' -and ![IO.Directory]::Exists($kit)) {
        $src = Join-Path $workshop 'sdk\lite\payload\python-windows-x64.tar.gz'
        Assert-WorkshopPath $src
        $hash = '71ffdf290e0483f0881e02518ecb9cedb449807856ae7dc76aa630e5acd00919'
        if ((Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash -ne $hash) { throw "SHA256 mismatch $src" }
        $stage = Join-Path $cache ('.python-' + [guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Path $stage | Out-Null
        try {
            & "$env:SystemRoot\System32\tar.exe" -xzf $src -C $stage
            if ($LASTEXITCODE -ne 0 -or ![IO.File]::Exists((Join-Path $stage 'python\python.exe'))) {
                throw 'Python extraction failed.'
            }
            [IO.Directory]::Move($stage, $kit)
        } finally {
            if ([IO.Directory]::Exists($stage)) {
                Assert-WorkshopPath $stage
                [IO.Directory]::Delete($stage, $true)
            }
        }
    }
    $python = Join-Path $kit 'python'
    $scripts = Join-Path $python 'Scripts'
    Assert-WorkshopPath $scripts
    $files = [ordered]@{
        'python.exe' = 'fee5ed8687d7e24ac045d833ecd1963396357988bc1d741212b8f372d0cf327a'
        'python3.dll' = 'b2af2cf5362ea3a0914d5ed6b9555afbade586a7eabe2368dff92a64b039085a'
        'python311.dll' = '79434e33ee4a548f5d5201478407531220f99b84132c9c760abb0ae60741450a'
        'vcruntime140.dll' = 'd5e4d9a3e835fa679450145d6a7d94e36573a509317111904d9b3712c30d9066'
        'vcruntime140_1.dll' = '1f2d41c4aa5db0bc33ebf7b66d72943a817d7ce6cbe880502a9403823633093f'
    }
    foreach ($name in $files.Keys) {
        $original = Join-Path $python $name
        $target = Join-Path $scripts $name
        Assert-WorkshopPath $original
        Assert-WorkshopPath $target
        if (![IO.File]::Exists($original) -or (Get-FileHash -LiteralPath $original -Algorithm SHA256).Hash -ne $files[$name]) {
            throw "Missing or changed Workshop Python file $original. Check the base installation."
        }
        if (![IO.File]::Exists($target) -and $action -eq 'setup') {
            [IO.Directory]::CreateDirectory($scripts) | Out-Null
            [IO.File]::Copy($original, $target, $false)
        }
        if (![IO.File]::Exists($target)) { throw "Missing $target. Run setup with this launcher." }
        if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $files[$name]) {
            throw "Changed IDF Python file $target. Nothing was overwritten."
        }
    }
}

function Initialize-WorkshopPreview {
    $name = 'AICookie-Preview-v0.5.0-release.zip'
    $digest = '867d4a09d7f60ddc12f0d189c106210f3fa8958376bbc9d6b6823a64919f695f'
    $bundle = Join-Path $activity $name
    Assert-WorkshopPath $bundle
    if (!(Test-Path -LiteralPath $bundle)) {
        if ($action -ne 'setup') { throw 'Missing v0.5.0 preview ZIP. Run setup with this launcher.' }
        $part = Join-Path $tempPath ([guid]::NewGuid().ToString('N') + '.part')
        try {
            Receive-WorkshopZip $part $name "https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.5.0/$name"
            Assert-WorkshopPath $part
            if ((Get-FileHash -LiteralPath $part -Algorithm SHA256).Hash -ne $digest) { throw "SHA256 mismatch $name" }
            [IO.File]::Move($part, $bundle)
        } finally {
            if ([IO.File]::Exists($part)) { [IO.File]::Delete($part) }
        }
    }
    $stream = [IO.File]::OpenRead($bundle)
    try {
        if ((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash -ne $digest) {
            throw "SHA256 mismatch $name. Keep the file and check with the host."
        }
        $runtime = Join-Path $cache '09967576cc91\python\python.exe'
        if ($action -in 'run','bin') {
            & $runtime -I -B -X utf8 $bundle $workshop $action $forward[1]
        } else {
            & $runtime -I -B -X utf8 $bundle $workshop $action
        }
        if ($LASTEXITCODE -ne 0) { throw "Preview v0.5.0 check failed ($LASTEXITCODE)." }
        if ($action -in 'setup','doctor') { Write-Host 'Workshop Preview v0.5.0 PASS' }
    } finally {
        $stream.Dispose()
    }
}

Initialize-WorkshopPython
Initialize-WorkshopPreview
if ($action -eq 'run') {
    $relative = $forward[1].Replace('\','/') -replace '^\./',''
    if ($relative -in 'tools/creator.py','workbuddy.py','tools/m1_play/check_services.py') {
        $forward[1] = "preview-v0.5.0-release/$relative"
    }
}
if ($action -eq 'bin') {
    $source = [string]$forward[1]
    if ([IO.Path]::IsPathRooted($source) -or $source -cnotmatch '\.c\z' -or
        $source -match '[:*?"<>|\x00-\x1f]|(^|[\\/])\.\.([\\/]|$)') {
        throw 'Pass one relative .c path, e.g. ideas/my-play.c or examples/original/stopwatch.c.'
    }
    $fullSource = [IO.Path]::GetFullPath((Join-Path $workshop $source))
    Assert-WorkshopPath $fullSource
    $examples = Join-Path $workshop 'examples\original'
    if ((!$fullSource.StartsWith("$ideas\", [StringComparison]::OrdinalIgnoreCase) -and
         !$fullSource.StartsWith("$examples\", [StringComparison]::OrdinalIgnoreCase)) -or
        ![IO.File]::Exists($fullSource)) {
        throw 'Choose an existing .c file in ideas/ or examples/original/.'
    }
    $probe = Join-Path $cache '09967576cc91\probe.sha256'
    Assert-WorkshopPath $probe
    if (![IO.File]::Exists($probe)) { throw 'Run .\start.ps1 setup before bin.' }
    Initialize-M1Module
    $forward = @('run', 'm1-v0.6.0/tools/workshop_bin.py', $source, '--hardware', $forward[3])
}
$sessionPaths = @{
    AICOOKIE_ENTRY = [IO.Path]::GetFileNameWithoutExtension($PSCommandPath)
    AICOOKIE_WORKSHOP_HOME = $cache
    M1_OUTPUT = $builds
    XDG_CACHE_HOME = $cachePath
    TEMP = $tempPath
    TMP = $tempPath
    TMPDIR = $tempPath
}
$previous = @{}
try {
    foreach ($key in $sessionPaths.Keys) {
        $previous[$key] = [Environment]::GetEnvironmentVariable($key)
        [Environment]::SetEnvironmentVariable($key, $sessionPaths[$key], 'Process')
    }
    & (Join-Path $workshop 'tools\workshop.ps1') @forward
    $status = $LASTEXITCODE
} finally {
    foreach ($key in $previous.Keys) {
        [Environment]::SetEnvironmentVariable($key, $previous[$key], 'Process')
    }
}
exit $status
