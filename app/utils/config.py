import os
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", env_file_encoding='utf-8', extra='ignore')
    
    # App
    PORT: int = 8080
    HOST: str = "0.0.0.0"
    
    # LLM
    LITE_LLM_KEY: str = ""  # Set via environment variable
    LITE_LLM_BASE_URL: str = "http://3.110.18.218"
    LLM_MODEL: str = "gemini-2.5-flash"  # Updated to available model 
    
    # Google
    GOOGLE_APPLICATION_CREDENTIALS: str = "credentials.json"
    GA4_PROPERTY_ID: str = "516771120"
    
    # SEO
    # Converted /edit URL to /export?format=xlsx format
    SEO_SHEET_URL: str = "https://docs.google.com/spreadsheets/d/1zzf4ax_H2WiTBVrJigGjF2Q3Yz-qy2qMCbAMKvl6VEE/export?format=xlsx"
    
    # Flags
    LLM_ENABLED: bool = True
    DEBUG: bool = True

settings = Settings()
