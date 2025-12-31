import json
import os
import uuid
from pathlib import Path

def fetch_config(file_name: str) -> dict:
    config_folder = r'backend/config'
    try:
        with open(os.path.join(config_folder, file_name), 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f'{os.path.join(config_folder, file_name)} does not exist!')
    except json.JSONDecodeError:
        print('Failed to parse config JSON')
    return {}

def flashcard_uuid(word: str, language: str) -> uuid.UUID:
    FLASHCARD_NAMESPACE = uuid.UUID("b6d4f2a2-1b3c-4c8b-9f91-111111111111")
    
    key = f"{language.lower()}::{word.lower()}"
    return uuid.uuid5(FLASHCARD_NAMESPACE, key)


def render_email(
    name: str,
    language: str,
    level: str,
    story: str,
    vocabulary_html: str,
) -> str:
    TEMPLATE_PATH = Path(r"./backend/templates/email_template.html")
    html = TEMPLATE_PATH.read_text(encoding="utf-8")

    replacements = {
        "{{name}}": name,
        "{{language}}": language,
        "{{level}}": level,
        "{{story}}": story,
        "{{vocabulary}}": vocabulary_html,
    }

    for key, value in replacements.items():
        html = html.replace(key, value)

    return html


def render_flashcards_table(flashcards):
    rows = []
    for fc in flashcards:
        rows.append(f"""
        <tr>
            <td style="border:1px solid #ddd;padding:8px;">{fc['word']}</td>
            <td style="border:1px solid #ddd;padding:8px;">{fc['meaning']}</td>
        </tr>
        """)

    return f"""
    <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;">
        <tr style="background:#f2f2f2;">
            <th style="border:1px solid #ddd;padding:8px;">Word</th>
            <th style="border:1px solid #ddd;padding:8px;">Meaning</th>
        </tr>
        {''.join(rows)}
    </table>
    """