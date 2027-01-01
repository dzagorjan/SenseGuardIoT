from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

class Settings(BaseSettings):

    # PostgreSQL config
    postgres_host: str = "db"
    postgres_port: int = 5432
    postgres_db: str = "senseguard"
    postgres_user: str = "senseguard_user"
    postgres_password: str

    # MQTT config
    mqtt_host: str = "mosquitto"
    mqtt_port: int = 1883
    mqtt_topic_prefix: str = "senseguard"
    mqtt_backend_client_id: str = "senseguard-backend"

    # App config
    app_name: str = "SenseGuard IoT API"
    app_version: str = "0.1.0"

    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore"
    )

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db
        )

    @property
    def mqtt_telemetry_topic(self) -> str:
        return (
            f"{self.mqtt_topic_prefix}/devices/+/telemetry"
        )

    @property
    def mqtt_command_topic(self) -> str:
        return f"{self.mqtt_topic_prefix}/simulator/commands"


settings = Settings()