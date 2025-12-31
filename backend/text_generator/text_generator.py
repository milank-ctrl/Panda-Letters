import os
from dataclasses import dataclass
from datetime import datetime
import re
from .config_handler import ConfigHandler
from openai.types.responses.response import Response
import json
from db_handler import SupabaseWrapper

def fill_placeholders(template: str, values: dict) -> str:
    """Replace placeholders like @KEY@ using values dict."""
    def replace(match):
        key = match.group(1)
        return str(values.get(key, f"<MISSING:{key}>"))
    return re.sub(r"@([A-Z_]+)@", replace, template)

@dataclass
class TextGenerator:
    config: ConfigHandler
    openai_client: 'OpenAI_client'
    subsciber_details: dict
    supabase_wrapper: SupabaseWrapper

    def __post_init__(self):
        self.prepare_prompt()

    def __call__(self, *args, **kwargs) -> dict | None:
        response = self.generate_response()
        if response is None:
            print('Generation failed!')
            error_msg = {"status": "ERROR", "message": "OpenAI Error: Empty response."}
            self.supabase_wrapper.insert_one("panda_logs", error_msg)
            return None

        # FileHandler.save(response)
        content = FileHandler.parse(response)

        if content is None:
            print('Parsing failed!')
            error_msg = {"status": "ERROR", "message": "OpenAI Error: Parsing failed."}
            self.supabase_wrapper.insert_one("panda_logs", error_msg)
            return None

        return content

    def prepare_prompt(self) -> str:
        values = {
            "TOPIC": self.config.topic,
            "LANGUAGE": self.subsciber_details.get("language"),
            "LANGUAGE_LEVEL": self.subsciber_details.get("language_level")
        }

        self.user_prompt = fill_placeholders(self.config.user_prompt, values)

    def generate_response(self) -> Response | None:
        try:
            return self.openai_client.responses.create(
                model=self.config.model,
                input=[
                    {"role": "system", "content": self.config.system_prompt},
                    {"role": "user", "content": self.user_prompt}
                ],
                max_output_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "daily_language_email",
                        "strict": True,
                        "schema": self.config.json_schema
                    }
                }
            )

        except Exception as e:
            print(f'OpenAI Error: {e}')
            error_msg = {"status": "ERROR", "message": str(e)}
            self.supabase_wrapper.insert_one("panda_logs", error_msg)
            return None


class FileHandler:
    ARCHIVE_DIR = r'backend/archive'

    @staticmethod
    def parse(response: Response) -> dict | None:
        content = response.output_text
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            print("Failed to parse JSON from model")
            print(response.output_text)
            return None

    @staticmethod
    def save(response: Response):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'response_{timestamp}'
        filepath = os.path.join(FileHandler.ARCHIVE_DIR, filename)

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(response.model_dump(), f, indent=4, ensure_ascii=False)
            print(f'Saved: {filepath}')
        except Exception as e:
            print(f'Failed to save: {e}')
            return None