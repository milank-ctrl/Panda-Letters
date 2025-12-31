import os
from openai import OpenAI
from dotenv import load_dotenv
from text_generator import ConfigHandler, TextGenerator
import resend
from db_handler import SupabaseWrapper
from utils import flashcard_uuid, render_email, render_flashcards_table
import resend


load_dotenv(r'backend/config/.env')


if __name__ == '__main__':
    supabase_url = os.environ.get("SUPABASE_URL")
    supabase_key = os.environ.get("SUPABASE_KEY")
    supabase_wrapper = SupabaseWrapper(supabase_url, supabase_key)
    
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    config = ConfigHandler(dev_mode=False)

    subscribers = supabase_wrapper.fetch_subscribers()

    for subscriber in subscribers:
        print(f"Generating for: {subscriber}")
        success_msg = {"status": "PENDING", "message": f'Generating: {subscriber["subscriber_id"]}'}
        supabase_wrapper.insert_one("panda_logs", success_msg)

        text_generator = TextGenerator(
            config=config, 
            openai_client=client, 
            subsciber_details = subscriber,
            supabase_wrapper = supabase_wrapper
            )
        lesson_data = text_generator()

        if lesson_data:
            lesson_data_trans = [
                {
                    **flashcard, 
                    "language": subscriber["language"], 
                    "word_id": str(flashcard_uuid(word=flashcard["word"], language=subscriber["language"]))
                }
                for flashcard in lesson_data["flashcards"]
            ]
            
            supabase_wrapper.upsert_bulk(
                table_name="flashcards",
                data_bulk=lesson_data_trans,
                on_conflict="word_id")
            
            user_links = [
                {
                    "user_id": subscriber["subscriber_id"],
                    "word_id": f["word_id"],
                }
                for f in lesson_data_trans
            ]

            supabase_wrapper.upsert_bulk(
                table_name="users_flashcards",
                data_bulk=user_links,
                on_conflict="id")

        resend.api_key = os.environ.get("RESEND_API_KEY")

        try:
            
            html = render_email(
                name=subscriber["name"],
                language=subscriber["language"],
                level=subscriber["language_level"],
                story=lesson_data["story"],
                vocabulary_html=render_flashcards_table(lesson_data["flashcards"]),
            )

            email = resend.Emails.send({
                "from": "Panda Letters <hello@learning.pandaletters.com>",
                "to": [subscriber["email"]],
                "subject": f"Your {subscriber['language']} story 🐼",
                "html": html,
            })
            print(email)
            success_msg = {"status": "COMPLETE", "message": f'Email delivered: {subscriber["subscriber_id"]}'}
            supabase_wrapper.insert_one("panda_logs", success_msg)
        except Exception as e:
            print(f"Error: {e}")
            error_msg = {"status": "ERROR", "message": str(e)}
            supabase_wrapper.insert_one("panda_logs", error_msg)

