# Writes the Claude Code chats of this project into two private text files.
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File tools\export_chats.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$chats = Join-Path $env:USERPROFILE (".claude\projects\" + ($root -replace '[^A-Za-z0-9]', '-'))
$utf8 = New-Object System.Text.UTF8Encoding($false)
$full = New-Object System.Text.StringBuilder
$mine = New-Object System.Text.StringBuilder

foreach ($file in Get-ChildItem $chats -Filter *.jsonl | Sort-Object LastWriteTime) {
    [void]$full.AppendLine("`n# Chat $($file.BaseName)")
    [void]$mine.AppendLine("`n# Chat $($file.BaseName)")
    foreach ($line in [System.IO.File]::ReadLines($file.FullName, $utf8)) {
        try { $e = $line | ConvertFrom-Json } catch { continue }
        if ($e.type -ne "user" -and $e.type -ne "assistant") { continue }
        if ($e.isMeta -or $e.isSidechain -or $e.isCompactSummary) { continue }
        $c = $e.message.content
        if ($c -is [string]) { $text = $c }
        else { $text = ($c | Where-Object { $_.type -eq "text" } | ForEach-Object { $_.text }) -join "`n" }
        $text = ($text -replace '(?s)<system-reminder>.*?</system-reminder>', '').Trim()
        if (-not $text) { continue }
        $who = "Claude"
        if ($e.type -eq "user") {
            $who = "fruk"
            [void]$mine.AppendLine("`n[$($e.timestamp)]`n$text")
        }
        [void]$full.AppendLine("`n## $who [$($e.timestamp)]`n$text")
    }
}
[System.IO.File]::WriteAllText((Join-Path $root "HANDOFF_CHATS_FULL.md"), $full.ToString(), $utf8)
[System.IO.File]::WriteAllText((Join-Path $root "HANDOFF_CHATS_YOUR_MESSAGES.md"), $mine.ToString(), $utf8)
"Exported to HANDOFF_CHATS_FULL.md and HANDOFF_CHATS_YOUR_MESSAGES.md"
