if ($action -in 'run','bin') {
    $bundle = Join-Path $activity '@ZIP@'
    Assert-WorkshopPath $bundle
    if (!(Test-Path -LiteralPath $bundle -PathType Leaf) -or (Get-FileHash -LiteralPath $bundle -Algorithm SHA256).Hash -ne '@HASH@') {
        throw 'Preview ZIP missing or changed. Keep the matching ZIP beside this launcher.'
    }
    $runtime = Join-Path $cache '09967576cc91\python\python.exe'
    if (![IO.File]::Exists((Join-Path $cache '09967576cc91\probe.sha256'))) { throw 'Run .\start-preview.ps1 setup first.' }
    & $runtime -I -B -X utf8 $bundle $workshop $action $forward[1]
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $relative = $forward[1].Replace('\','/')
    if ($action -eq 'run' -and $relative -cin 'tools/creator.py','workbuddy.py','tools/m1_play/check_services.py') {
        $forward[1] = "preview-v@VERSION@/$relative"
    }
}
