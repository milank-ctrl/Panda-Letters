from dataclasses import dataclass
from mailersend import MailerSendClient, EmailBuilder


@dataclass
class EmailHandler:
    mail_client: MailerSendClient
    lesson_data: dict
    subsciber_details: dict
    from_email: str = "hello@pandaletters.com"
    from_name: str = "Panda Letters"
    template_id: str = "jy7zpl9dmdog5vx6"

    def __post_init__(self):
        self.subject: str = f"Daily {self.subsciber_details['language']} Panda"
        self.to_email: str = self.subsciber_details["email"]
        self.name: str = self.subsciber_details["name"]
        self.story: str = self.lesson_data.get("story", "")
        self.flashcards: list = self.lesson_data.get("flashcards", [])

    def build_email(self) -> EmailBuilder:
        email_builder = (
            EmailBuilder()
            .from_email(self.from_email, self.from_name)
            .to(self.to_email)
            .subject(self.subject)
            .template(self.template_id)
            .personalize_many([{
                "email": self.to_email,
                "data": {
                    "story": self.story,
                    "flashcards": self.flashcards,
                    "name": self.name
                }
            }])
        )

        return email_builder.build()

    def send_email(self):
        email = self.build_email()
        try:
            response = self.mail_client.emails.send(email)
            print("Email sent out successfully", response)
        except Exception as e:
            print("Error sending email: ", e)


"""

email_handler = EmailHandler(lesson_data=lesson_data, to_email="milank.ctrl@gmail.com")
email_handler.send_email()

{'story': 'Svemir je veliki i pun zvezda. Planete se kreću oko Sunca. Ljudi istražuju svemir pomoću satelita i teleskopa.', 
'flashcards': [{'word': 'svemir', 'meaning': 'space, universe'}, {'word': 'zvezda', 'meaning': 'star'}, {'word': 'planeta', 'meaning': 'planet'}, {'word': 'Sonce', 'meaning': 'Sun'}, {'word': 'istraživati', 'meaning': 'to explore, to research'}]}

email = (EmailBuilder()
         .from_email("hello@pandaletters.com", "Test Domain")
         .to("kocza.milan@gmail.com")
         # .to_many([{"email": "kocza.milan@gmail.com", "name": "Milan"}])
         .subject("Hello from MailerSend!")
         .template("jy7zpl9dmdog5vx6")
         .personalize_many([{
                "email": "kocza.milan@gmail.com",
                "data": {
                    "story": "long story long story",
                    "elements": [{"Word": "Test", "Meaning": "Test"}]
                }
            }])
         .build())

response = ms.emails.send(email)
"""