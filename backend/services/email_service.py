import resend
from dataclasses import dataclass
from utils import render_email, render_flashcards_table

@dataclass
class EmailService:
    subscriber: dict
    lesson_data: dict
    service_email: str = "Panda Letters <hello@learning.pandaletters.com>"

    def __post_init__(self):
        self.html = self.generate_html()
        self.recipient = self.subscriber["email"]
        self.subject = f"Your {self.subscriber['language']} story 🐼"

    def generate_html(self) -> None:
        return render_email(
            name=self.subscriber["name"],
            language=self.subscriber["language"],
            level=self.subscriber["language_level"],
            story=self.lesson_data["story"],
            vocabulary_html=render_flashcards_table(self.lesson_data["flashcards"]),
            )

    def send_lesson(self) -> dict:

        return resend.Emails.send({  
            "from": self.service_email,
            "to": [self.recipient],
            "subject": self.subject,
            "html": self.html,
            })