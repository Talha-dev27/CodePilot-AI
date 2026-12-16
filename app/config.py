from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    github_app_client_id: str = ""
    github_app_client_secret: str = ""
    github_app_redirect_uri: str = "http://localhost:8000/auth/github/callback"
    database_url: str = Field(validation_alias=AliasChoices("DATABASE_URL", "POSTGRES_URL", "database_url"))
    session_secret: str
    token_encryption_key: str
    app_base_url: str = "http://localhost:8000"
    provider_name: str = "groq"
    provider_base_url: str = "https://api.groq.com/openai/v1"
    provider_api_key: str = ""
    model_name: str = "openai/gpt-oss-120b"
    request_timeout_seconds: float = 45
    max_output_tokens: int = 2048
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
