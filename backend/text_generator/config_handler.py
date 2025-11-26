from dataclasses import dataclass
from utils import fetch_config
import random

@dataclass
class ConfigHandler:
    openai_config: dict = None
    dev_mode: bool = True

    def __post_init__(self):
        self.openai_config = fetch_config('prompt.json')
        if not self.openai_config:
            raise ValueError('OpenAI config not loaded.')

        self.system_prompt: str = "\n".join(self.openai_config.get('system_prompt'))
        self.temperature: float = self.openai_config.get('temperature', 0.9)
        self.model: str = self.openai_config.get('model', 'gpt-4.1-mini')
        max_tokens_dict = self.openai_config.get('max_output_tokens', {"dev": 150, "prod": 450})
        self.max_tokens = max_tokens_dict["dev"] if self.dev_mode else max_tokens_dict["prod"]

        user_prompt_dict = self.openai_config.get('user_prompt', {"dev": "", "prod": ""})
        self.user_prompt = user_prompt_dict["dev"] if self.dev_mode else user_prompt_dict["prod"]
        self.topic = random.choice(self.openai_config["prompt_topics"])
        self.json_schema = self.openai_config.get('response_format')