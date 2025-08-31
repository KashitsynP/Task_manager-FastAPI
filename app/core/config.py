from dotenv import load_dotenv
from pydantic_settings import BaseSettings


# Загружаем переменные из .env файла
load_dotenv()


class Settings(BaseSettings):

    DEBUG: bool = False

    # Настройки сервера
    HOST: str
    PORT: int

    # Database
    POSTGRES_HOST: str
    POSTGRES_PORT: str
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    DATABASE_URL: str

    # API
    APP_VERSION: str = "/api/v1"
    APP_NAME: str = "API Справочник организаций"

    # Security
    SECRET_KEY: str = ""

    # CORS
    CORS_ORIGINS: str = ["*"]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
