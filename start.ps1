# AICookie Workshop v0.4.0, Windows x64. Copy this one file to the activity folder.
# Windows PowerShell 5.1 or PowerShell 7. Only setup and bin can fetch release assets.
$ErrorActionPreference = 'Stop'
$forward = @($args)
if ($forward.Count -eq 0) { $forward = @('setup') }
$action = $forward[0]
if ($action -cnotin 'setup','doctor','run','bin' -or
    ($action -in 'setup','doctor' -and $forward.Count -ne 1) -or
    ($action -eq 'bin' -and $forward.Count -ne 2) -or
    ($action -eq 'run' -and $forward.Count -lt 2)) {
    throw 'Use .\start.ps1 [setup | doctor | run script.py [args...] | bin ideas/my-play.c]'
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
        'tools\workshop_bin.py' = 'e3fb68aa3c7eb1f4ba58918ad0309e10a405e8301811fffc833ecbe189b44cb7'
        'module.json' = '0f40bab88076a56a9a91fbb626ace1cf08e00714dbfd3f7a583cfc182300c1b6'
    }
    foreach ($relative in $checks.Keys) {
        $file = Join-Path $Folder $relative
        Assert-WorkshopPath $file
        if (![IO.File]::Exists($file) -or (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $checks[$relative]) {
            throw "Missing or changed M1 v0.4.0 file at $file. Nothing will be replaced."
        }
    }
}

function Initialize-M1Module {
    $target = Join-Path $workshop 'm1-v0.4.0'
    Assert-WorkshopPath $target
    if (!(Test-Path -LiteralPath $target)) {
        $scratch = Join-Path $activity ('.m1-' + [guid]::NewGuid().ToString('N'))
        New-Item -Path $scratch -ItemType Directory | Out-Null
        try {
            $address = 'https://github.com/AICookie-Go/AICookie-Workshop/releases/download/v0.4.0/AICookie-M1-v0.4.0.zip'
            Expand-WorkshopZip $scratch 'AICookie-M1-v0.4.0.zip' $address '129daf8004d0e597f98ba4628cd6d3f6efded651867484041008bc4b755316eb'
            $staged = Join-Path $scratch 'content'
            Assert-M1Module $staged
            [IO.Directory]::Move($staged, $target)
        } finally {
            Assert-WorkshopPath $scratch
            [IO.Directory]::Delete($scratch, $true)
        }
    }
    Assert-M1Module $target
    Write-Host 'Verified M1 v0.4.0. Building a local app BIN for M1 V1.1 only. No device will be flashed.'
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
Preview with & .\start.ps1 run workbuddy.py ideas/my-play.c --port 0, using the actual file name.
When asked for a BIN, use & .\start.ps1 bin ideas/my-play.c or & .\start.ps1 bin examples/original/stopwatch.c.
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
    $forward = @('run', 'm1-v0.4.0/tools/workshop_bin.py', $source)
}
$sessionPaths = @{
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
