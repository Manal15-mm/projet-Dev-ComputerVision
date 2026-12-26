from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = "gestoai-secret-key-change-me-32chars-min!"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    DATABASE_URL: str = "sqlite:///./gestoai.db"

settings = Settings()