from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str

    user_service_url: str = "http://user-service:8001"
    product_service_url: str = "http://product-service:8002"

    model_config = SettingsConfigDict(
        extra="ignore"
    )


settings = Settings()
