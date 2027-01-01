$ErrorActionPreference = 'Stop'
[Console]::InputEncoding = New-Object System.Text.UTF8Encoding($false)
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
function Send-Event($value) {
    [Console]::WriteLine(($value | ConvertTo-Json -Compress -Depth 4))
}
$engine = $null
$speaker = $null
try {
    Add-Type -AssemblyName System.Speech
    $recognizers = [System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers()
    $recognizer = $recognizers | Where-Object { $_.Culture.Name -eq 'en-US' } | Select-Object -First 1
    if (-not $recognizer) {
        $recognizer = $recognizers | Where-Object { $_.Culture.TwoLetterISOLanguageName -eq 'en' } | Select-Object -First 1
    }
    if (-not $recognizer) { throw 'Install an English Windows speech recognition language pack first.' }
    $engine = New-Object System.Speech.Recognition.SpeechRecognitionEngine($recognizer)
    $speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
    $speaker.SetOutputToDefaultAudioDevice()
    $commands = @(
        'open notepad', 'open calculator', 'open file explorer',
        'open google', 'open youtube', 'search for', 'search google',
        'scroll down', 'scroll up', 'go back', 'go forward',
        'click result one', 'click result two', 'click result three',
        'click result four', 'click result five', 'close browser',
        'write note', 'time', 'date', 'help', 'go to sleep', 'exit'
    )
    $phrases = New-Object System.Speech.Recognition.Choices
    $phrases.Add([string[]]@('hey nat'))
    $phrases.Add([string[]]$commands)
    foreach ($prefix in @('hey nat')) {
        $phrases.Add([string[]]@($commands | ForEach-Object { "$prefix $_" }))
    }
    $builder = New-Object System.Speech.Recognition.GrammarBuilder
    $builder.Culture = $recognizer.Culture
    $builder.Append($phrases)
    $commandGrammar = New-Object System.Speech.Recognition.Grammar($builder)
    $dictation = New-Object System.Speech.Recognition.DictationGrammar
    $engine.LoadGrammar($commandGrammar)
    $engine.SetInputToDefaultAudioDevice()
    $mode = 'commands'
    $speaker.Speak('NAT is ready. Say hey nat.')
    while ($true) {
        $result = $engine.Recognize([TimeSpan]::FromSeconds(15))
        if ($null -eq $result -and $mode -eq 'commands') { continue }
        $heard = ''
        if ($null -ne $result -and $result.Confidence -ge 0.35) { $heard = $result.Text }
        if (-not $heard -and $mode -eq 'commands') { continue }
        $audio = ''
        if ($null -ne $result -and $null -ne $result.Audio) {
            $stream = New-Object System.IO.MemoryStream
            try {
                $result.Audio.WriteToWaveStream($stream)
                $audio = [Convert]::ToBase64String($stream.ToArray())
            } finally { $stream.Dispose() }
        }
        Send-Event @{ text = $heard; mode = $mode; audio = $audio }
        $line = [Console]::ReadLine()
        if ($null -eq $line) { break }
        $reply = $line | ConvertFrom-Json
        if ($reply.stop) { if ($reply.say) { $speaker.Speak([string]$reply.say) }; break }
        if ($reply.mode -ne $mode) {
            $engine.UnloadAllGrammars()
            if ($reply.mode -eq 'dictation') { $engine.LoadGrammar($dictation) }
            else { $engine.LoadGrammar($commandGrammar) }
            $mode = [string]$reply.mode
        }
        if ($reply.say) { $speaker.Speak([string]$reply.say) }
    }
} catch {
    Send-Event @{ error = $_.Exception.Message }
    exit 1
} finally {
    if ($engine) { $engine.Dispose() }
    if ($speaker) { $speaker.Dispose() }
}
