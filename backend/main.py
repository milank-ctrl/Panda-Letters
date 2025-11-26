import os
from openai import OpenAI
from dotenv import load_dotenv
from db_handler import FlashcardRepository
from text_generator import ConfigHandler, TextGenerator
from email_handler import EmailHandler
from mailersend import MailerSendClient


load_dotenv(r'backend/config/.env')

if __name__ == '__main__':
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    config = ConfigHandler(dev_mode=False)

    text_generator = TextGenerator(config=config, openai_client=client)
    lesson_data = text_generator()
    # print(lesson_data)

    # flashcard_db = FlashcardRepository("database/flashcards.json")
    # flashcard_db.insert_many(lesson_data['flashcards'])

    mail_client = MailerSendClient(os.getenv("MAILERSEND_API_KEY"))
    email_handler = EmailHandler(mail_client=mail_client, lesson_data=lesson_data, to_email="kocza.milan@gmail.com")
    email_handler.send_email()

