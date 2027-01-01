"""NAT voice assistant for Windows. All voice actions require speaker verification."""
import base64
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
APPS = {"open notepad": "notepad.exe", "open calculator": "calc.exe",
        "open file explorer": "explorer.exe"}
RESULTS = {"click result one": "click result 1", "click result two": "click result 2",
           "click result three": "click result 3", "click result four": "click result 4",
           "click result five": "click result 5"}

class Controller:
    def __init__(self, browser):
        self.browser = browser
        self.active_until = 0
        self.pending = None

    def reject(self):
        # A failed voice match cannot finish a pending dictation or keep a session active.
        self.pending = None
        self.active_until = 0

    def handle_verified(self, phrase, mode):
        now = time.monotonic()
        if mode == "dictation":
            action, self.pending = self.pending, None
            if not action or now > self.active_until or not phrase.strip():
                return "No input received."
            if action == "search":
                return self.browser.execute("search", phrase)
            if action == "note":
                from speaker import DATA
                folder = DATA / "notes"
                folder.mkdir(parents=True, exist_ok=True)
                path = folder / ("note-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".txt")
                path.write_text(phrase, encoding="utf-8")
                subprocess.Popen(["notepad.exe", str(path)])
                return "Note saved and opened."
            return "No pending action."
        command = phrase.lower().strip(" .,! ?")
        for wake in ("hey nat",):
            if command == wake or command.startswith(wake + " "):
                self.active_until = now + 90
                command = command[len(wake):].strip()
                if not command:
                    return "Yes, I am listening."
                break
        if now > self.active_until:
            return ""
        self.active_until = now + 90
        if command in APPS:
            try:
                subprocess.Popen([APPS[command]], shell=False)
                return "Opening " + command[5:] + "."
            except OSError:
                return "The app could not be opened."
        if command == "open google":
            return self.browser.execute("google")
        if command == "open youtube":
            return self.browser.execute("youtube")
        if command in ("search for", "search google", "write note"):
            self.pending = "note" if command == "write note" else "search"
            return "Dictate your note." if self.pending == "note" else "What should I search for?"
        if command in ("scroll down", "scroll up", "close browser"):
            return self.browser.execute(command)
        if command in ("go back", "go forward"):
            return self.browser.execute(command[3:])
        if command in RESULTS:
            return self.browser.execute(RESULTS[command])
        if command == "time":
            return datetime.datetime.now().strftime("The time is %I:%M %p.")
        if command == "date":
            return datetime.datetime.now().strftime("Today is %A, %B %d, %Y.")
        if command == "go to sleep":
            self.reject()
            return "Going to sleep."
        if command == "help":
            return ("Try open Google, search for, scroll down, go back, click result one, "
                    "open notepad, write note, time, or exit.")
        if command == "exit":
            return "Goodbye."
        return ""

def main():
    if os.name != "nt":
        print("NAT voice mode requires Windows.")
        return 1
    try:
        from speaker import Speaker
        from browser import Browser
        speaker = Speaker()
    except Exception as exc:
        print("Cannot start voice verification:", exc)
        return 1
    browser = Browser()
    controller = Controller(browser)
    proc = subprocess.Popen(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                             "-File", str(ROOT / "voice.ps1")],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    try:
        for line in proc.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("error"):
                print("Speech error:", event["error"])
                return 1
            phrase = event.get("text", "")
            try:
                wav = base64.b64decode(event.get("audio", ""), validate=True)
                from speaker import match_threshold
                accepted, score = speaker.verify(wav, match_threshold())
            except Exception as exc:
                print("Verification error:", exc)
                accepted, score = False, 0.0
            if not accepted:
                print(f"Voice rejected ({score:.2f}).", flush=True)
                controller.reject()
                reply = {"say": "", "mode": "commands", "stop": False}
            else:
                print("Verified >", phrase, flush=True)
                reply_text = controller.handle_verified(phrase, event.get("mode", "commands"))
                print("NAT >", reply_text, flush=True)
                reply = {"say": reply_text,
                         "mode": "dictation" if controller.pending else "commands",
                         "stop": event.get("mode") == "commands" and
                                 phrase.lower().strip(" .,! ?") in ("exit", "hey nat exit")
                                 and reply_text == "Goodbye."}
            proc.stdin.write(json.dumps(reply, ensure_ascii=True) + "\n")
            proc.stdin.flush()
            if reply["stop"]:
                break
    except (KeyboardInterrupt, BrokenPipeError):
        pass
    finally:
        browser.close()
        if proc.poll() is None:
            proc.terminate()
        proc.wait()
    return 0

if __name__ == "__main__":
    sys.exit(main())
