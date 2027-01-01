# NAT — Natasha voice assistant v1.2

Windows 11 voice assistant with the wake phrase “Hey NAT”, local speaker matching, and browser commands.

## Install

1. Install 64-bit Python 3.11 with the Python launcher (`py`).
2. Extract the whole ZIP into a folder.
3. Enable microphone access for desktop apps in Windows Settings > Privacy & security > Microphone.
4. Install an English speech recognition language pack in Windows language settings. NAT requires a compatible Windows .NET System.Speech recognizer.
5. Run **Setup.bat**. Internet access and several GB of free space may be needed for Python packages and Chromium.
6. Run **Enroll-Voice.bat**. Record five natural sentences in your own voice in a quiet room.
7. Run **Check-Voice.bat** to check a fresh recording. You can have another person check too.
8. Run **Start-NAT.bat** and keep the window open.

## Windows setup fix

This release installs webrtcvad-wheels as a prebuilt Windows wheel. Setup installs Resemblyzer separately with --no-deps to avoid compiling the original webrtcvad package. Use Python 3.11 x64.

## Model compatibility

This source includes a loader that converts the installed Resemblyzer 0.1.4 bundled checkpoint to a modern PyTorch format. Install dependencies from the trusted package index using Setup.bat. The converted model and voice profile stay in the local NAT data directory.

## Using NAT

Say “Hey NAT open Google”, or say “Hey NAT”, wait for the response, and give a command. The session remains active for 90 seconds after a verified command. Each command and dictated query is checked independently.

- “Open Google” / “Open YouTube”
- “Search for” or “Search Google”, then dictate your query when prompted
- “Scroll down” / “Scroll up”
- “Go back” / “Go forward”
- “Click result one” through “Click result five” on Google search results
- “Close browser”
- “Open Notepad” / “Open calculator” / “Open file explorer”
- “Write note”, then dictate a note. NAT saves it locally and opens it in Notepad.
- “Time” / “Date” / “Help” / “Go to sleep” / “Exit”

NAT controls its own Chromium window and profile. It does not control an existing Chrome window. Google consent screens may need manual interaction. Search result selection uses visible result headings and can fail if Google changes its page layout. General control of every app is not implemented.

## Voice matching and privacy

The profile is stored at `%LOCALAPPDATA%\NAT\voice_profile.npz`. Browser profile and notes are also under `%LOCALAPPDATA%\NAT`. Enrollment stores a voice embedding locally and does not save raw recordings. Delete the profile to remove it, then enroll again if needed.

Voice matching is experimental. It can reject the owner or accept another speaker, especially with short phrases. It cannot reliably prevent replay or synthetic voices. Do not use it to authorize payments, passwords, or sensitive operations. A longer combined command such as “Hey NAT open Google” provides more speech for matching. The default similarity threshold is 0.75 in config.json. Check your own and other voices before relying on it. Raising the threshold can reduce acceptance of other voices while increasing false rejections.

## Troubleshooting

- If setup fails, check the Python 3.11 launcher and the error shown in the window. Dependency downloads may take time.
- If speech recognition cannot start, check the installed English recognizer and default microphone. Some Windows installations lack a compatible System.Speech recognizer.
- If NAT rejects your voice, check microphone input and re-enroll in a quiet room. Short words can be difficult to verify.
- For browser errors, rerun Setup.bat and check the NAT Chromium window for consent prompts.
- Commands and recognition currently use English. Tamil and Thanglish speech recognition are not included.
- Run `.venv\Scripts\python.exe -m unittest -v` from the extracted folder to run controller tests.
