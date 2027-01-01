"""Controls only NAT's own Chromium window and its tabs."""
from speaker import DATA

class Browser:
    def __init__(self):
        self.playwright = None
        self.context = None
        self.page = None

    def ensure(self):
        if self.context is None:
            from playwright.sync_api import sync_playwright
            self.playwright = sync_playwright().start()
            try:
                DATA.mkdir(parents=True, exist_ok=True)
                self.context = self.playwright.chromium.launch_persistent_context(
                    str(DATA / "browser-profile"), headless=False)
            except Exception:
                self.playwright.stop()
                self.playwright = None
                raise
        if self.page is None or self.page.is_closed():
            self.page = self.context.new_page()
        return self.page

    def execute(self, action, argument=None):
        try:
            page = self.ensure()
            if action == "google":
                page.goto("https://www.google.com", wait_until="domcontentloaded")
            elif action == "youtube":
                page.goto("https://www.youtube.com", wait_until="domcontentloaded")
            elif action == "search":
                if not page.url.startswith("https://www.google."):
                    page.goto("https://www.google.com", wait_until="domcontentloaded")
                box = page.locator('textarea[name="q"], input[name="q"]').first
                box.wait_for(timeout=15000)
                box.fill(argument)
                box.press("Enter")
            elif action == "scroll down":
                page.mouse.wheel(0, 650)
            elif action == "scroll up":
                page.mouse.wheel(0, -650)
            elif action == "back":
                page.go_back(wait_until="domcontentloaded")
            elif action == "forward":
                page.go_forward(wait_until="domcontentloaded")
            elif action == "close browser":
                self.close()
                return "NAT browser closed."
            elif action.startswith("click result "):
                # Select visible Google result headings, then follow their enclosing links.
                if not page.url.startswith("https://www.google."):
                    return "Open Google search results first."
                index = int(action.rsplit(" ", 1)[1]) - 1
                heading = page.locator("a:has(h3):visible").nth(index)
                heading.click(timeout=10000)
            return "Done."
        except Exception as exc:
            print("Browser error:", exc, flush=True)
            return "Browser action failed. Check the NAT browser window and setup."

    def close(self):
        if self.context is not None:
            self.context.close()
            self.context = None
            self.page = None
        if self.playwright is not None:
            self.playwright.stop()
            self.playwright = None
