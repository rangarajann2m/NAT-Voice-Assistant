import unittest
from unittest.mock import Mock, patch
from main import Controller

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.browser = Mock()
        self.browser.execute.return_value = "Done."
        self.bot = Controller(self.browser)

    def test_no_session(self):
        self.assertEqual(self.bot.handle_verified("open google", "commands"), "")
        self.browser.execute.assert_not_called()

    def test_wake_and_search(self):
        self.bot.handle_verified("hey nat", "commands")
        self.bot.handle_verified("open google", "commands")
        self.browser.execute.assert_called_with("google")
        self.bot.handle_verified("search for", "commands")
        self.bot.handle_verified("Tamil cinema", "dictation")
        self.browser.execute.assert_called_with("search", "Tamil cinema")

    def test_rejection_cancels_pending(self):
        self.bot.handle_verified("hey nat search for", "commands")
        self.bot.reject()
        self.bot.handle_verified("secret", "dictation")
        self.browser.execute.assert_not_called()

    def test_navigation(self):
        self.bot.handle_verified("hey nat open google", "commands")
        self.bot.handle_verified("click result one", "commands")
        self.browser.execute.assert_called_with("click result 1")
        self.bot.handle_verified("go back", "commands")
        self.browser.execute.assert_called_with("back")

    def test_sleep(self):
        self.bot.handle_verified("hey nat", "commands")
        self.bot.handle_verified("go to sleep", "commands")
        self.assertEqual(self.bot.handle_verified("open google", "commands"), "")
        self.browser.execute.assert_not_called()

if __name__ == "__main__":
    unittest.main()
