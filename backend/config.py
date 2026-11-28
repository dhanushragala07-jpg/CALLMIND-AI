import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv('APP_NAME', 'CALLMIND AI')
    database_path: str = os.getenv('DATABASE_PATH', './data/callmind.db')
    openai_api_key: str = os.getenv('OPENAI_API_KEY', '')
    openai_model: str = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
    openai_base_url: str = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1').rstrip('/')
    twilio_auth_token: str = os.getenv('TWILIO_AUTH_TOKEN', '')
    public_base_url: str = os.getenv('PUBLIC_BASE_URL', '').rstrip('/')
settings = Settings()
