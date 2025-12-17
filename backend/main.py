import os
from openai import OpenAI
from dotenv import load_dotenv
from text_generator import ConfigHandler, TextGenerator
from email_handler import EmailHandler
from mailersend import MailerSendClient
from db_handler import SupabaseWrapper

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

        mail_client = MailerSendClient(os.getenv("MAILERSEND_API_KEY"))
        email_handler = EmailHandler(
            mail_client=mail_client, 
            lesson_data=lesson_data, 
            subsciber_details = subscriber,
            supabase_wrapper = supabase_wrapper
            )
        try:
            email_response = email_handler.send_email()
            supabase_wrapper.insert_one(table_name="email_history", data_dict={"subscriber_id": subscriber["subscriber_id"], "email_id": email_response["id"]})
            
            success_msg = {"status": "COMPLETE", "message": f'Email delivered: {subscriber["subscriber_id"]}'}
            supabase_wrapper.insert_one("panda_logs", success_msg)
        except Exception as e:
            print(f"Error: {e}")
            error_msg = {"status": "ERROR", "message": str(e)}
            supabase_wrapper.insert_one("panda_logs", error_msg)

