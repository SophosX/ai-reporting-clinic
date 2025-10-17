from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application settings
    PROJECT_NAME: str = "Medical Reports"
    
    # Authentication settings
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 hours (8 * 60 minutes)
    
    # Database settings
    SQLALCHEMY_DATABASE_URI: str
    
    # AI Service Configuration
    AI_PROVIDER: str = "openai"  # "openai", "azure", or "uni"
    
    # OpenAI settings (for testing)
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o"
    
    # Azure OpenAI settings (for production)
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_MODEL: str = "gpt-4o"
    AZURE_API_VERSION: str = "2025-01-01-preview"
    
    # University API settings (custom endpoint)
    UNI_API_KEY: str = ""
    UNI_API_ENDPOINT: str = "https://api.truhn.ai"
    UNI_API_MODEL: str = "gpt-5"
    
    # CORS settings
    CORS_ORIGINS: str = ""
    
    # Configure environment variables loading
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


# Create instance
settings = Settings()