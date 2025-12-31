from dataclasses import dataclass
from mailersend import MailerSendClient, EmailBuilder
from db_handler import SupabaseWrapper

@dataclass
class MailerSendClient:
    mail_client: MailerSendClient
    lesson_data: dict
    subsciber_details: dict
    supabase_wrapper: SupabaseWrapper
    from_email: str = "hello@pandaletters.com"
    from_name: str = "Panda Letters"
    template_id: str = "0p7kx4xrqmm49yjr"

    def __post_init__(self):
        self.subject: str = f"Daily {self.subsciber_details['language']} Panda"
        self.to_email: str = self.subsciber_details["email"]
        self.name: str = self.subsciber_details["name"]
        self.level: str = self.subsciber_details["language_level"]
        self.language: str = self.subsciber_details["language"]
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
                    "name": self.name,
                    "level": self.level,
                    "language": self.language
                }
            }])
        )

        return email_builder.build()

    def send_email(self) -> dict:
        email = self.build_email()
        try:
            response = self.mail_client.emails.send(email)
            print("Email sent out successfully")
            return response
        except Exception as e:
            print("Error sending email: ", e)
            error_msg = {"status": "ERROR", "message": str(e)}
            self.supabase_wrapper.insert_one("panda_logs", error_msg)
