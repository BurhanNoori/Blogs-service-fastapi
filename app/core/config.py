from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings. Each field is read from an environment variable of the same
    name (case-insensitive) or from the .env file; the defaults are for local dev."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./blog.db"
    sql_echo: bool = True  # print every SQL statement - great for learning

    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 60

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"

    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_email: str = "your-email@gmail.com"
    smtp_password: str = ""  # Gmail App Password, not your normal password


settings = Settings()
