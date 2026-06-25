# backend/app/core/config.py

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables and .env file.
    Pydantic automatically validates datatypes and defaults.
    """
    # Database Settings
    DATABASE_URL: str = Field(..., description="PostgreSQL Connection URL")
    
    # Redis Settings
    REDIS_URL: str = Field("redis://localhost:6379", description="Redis Pub/Sub Connection URL")
    
    # AI Pipeline Settings
    GEMINI_API_KEY: str = Field(..., description="Google Gemini API Key")
    ALERT_THRESHOLD: float = Field(0.75, description="Negative sentiment score threshold to trigger Gemini Flash (Tier 2)")
    
    # Social Media Settings
    TWITTER_BEARER_TOKEN: str = Field("placeholder", description="Twitter Bearer Token")
    REDDIT_CLIENT_ID: str = Field("placeholder", description="Reddit Client ID")
    REDDIT_CLIENT_SECRET: str = Field("placeholder", description="Reddit Client Secret")
    REDDIT_USER_AGENT: str = Field("SentimentMonitor/1.0", description="Reddit User Agent")
    
    # Security Settings
    SECRET_KEY: str = Field("secret_key_placeholder", description="Secret key for security features")

    # Load configuration from .env file
    # If the file is not found, it will try to load from environment variables directly
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore" # Ignore extra env variables not specified in class
    )

# Create a singleton settings object to be imported across the application
settings = Settings()
