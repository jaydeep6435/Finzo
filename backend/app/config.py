from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    APP_ENV: str = "development"
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    
    # Database
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/finzo_db"
    DATABASE_SOURCE: str = "postgres"
    
    # Demo Mode Config
    DEMO_MODE: bool = False
    DEMO_ALLOWED_CUSTOMERS: list = ["C18859", "C25828", "C12344", "C18659", "C1109", "C13639", "C12211", "C10872"]
    
    # Data Repositories Config
    DATA_DIR: str = "../Data"
    CUSTOMER_DATA_SOURCE: str = "mock"
    CUSTOMER_DATA_PATH: Optional[str] = "../Data/customer360.csv"
    PRODUCT_DATA_PATH: Optional[str] = "../Data/product_catalog.csv"
    CAMPAIGN_DATA_PATH: Optional[str] = "../Data/campaign_history_.csv"
    
    # ML Model Config
    ML_MODEL_SOURCE: str = "local"
    ML_MODEL_ROOT: str = "../ML-Model/ML"
    ML_MODEL_PATH: Optional[str] = None
    ML_MODEL_VERSION: str = "step9a-v1"
    
    # Future GenAI API Keys
    GENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    

    
    # Cloudinary Product Asset Config
    CLOUDINARY_CLOUD_NAME: str = "ditubksgl"
    CLOUDINARY_BASE_URL: str = "https://res.cloudinary.com"
    PRODUCT_LANDING_BASE_URL: str = "https://finzo.bank/products"
    PRODUCT_ASSETS_LOCAL_DIR: str = "data/product_assets"

    # SendGrid Email Config
    SENDGRID_API_KEY: Optional[str] = None
    EMAIL_FROM: Optional[str] = "noreply@finzo.com"
    EMAIL_FROM_NAME: Optional[str] = "Finzo Support"
    
    # Dograh AI Voice Config
    DOGRAH_API_KEY: Optional[str] = None
    DOGRAH_AGENT_UUID: Optional[str] = None

    # Vobiz Telephony Config
    VOBIZ_AUTH_ID: Optional[str] = None
    VOBIZ_AUTH_TOKEN: Optional[str] = None
    VOBIZ_PHONE_NUMBER: Optional[str] = None
    VOBIZ_SIP_ENDPOINT: Optional[str] = None
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
