import requests, os
from dotenv import load_dotenv

load_dotenv(override=True)
PUSHOVER_USER_KEY = os.getenv("PUSHOVER_USER_KEY")
PUSHOVER_API_TOKEN = os.getenv("PUSHOVER_API_TOKEN")
PUSHOVER_API_URL = "https://api.pushover.net/1/messages.json"

class NotifierAgent:
    def __init__(self):
        self.PUSHOVER_USER_KEY = PUSHOVER_USER_KEY
        self.PUSHOVER_API_TOKEN = PUSHOVER_API_TOKEN
        self.PUSHOVER_API_URL = PUSHOVER_API_URL

    def notify(self, message):
        requests.post(self.PUSHOVER_API_URL, data={"message": message, "user": self.PUSHOVER_USER_KEY, "token": self.PUSHOVER_API_TOKEN})


if __name__ == "__main__":
    notifier = NotifierAgent()
    notifier.notify("Test notification from NotifierAgent")