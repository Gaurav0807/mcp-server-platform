from pydantic_settings import BaseSettings, SettingsConfigDict

class MCPSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DATAUTILITY_MCP_")

    SERVER_NAME: str = "Data Utility Server"
    HOST: str = "127.0.0.1"
    PORT: int = 8001
    SERVER_KEY: str
    ALLOWED_ORIGINS: list[str] = []