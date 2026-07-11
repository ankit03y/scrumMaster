"""
Configuration management for Enterprise AI Platform.
Uses pydantic-settings for type-safe configuration with environment variable support.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from functools import lru_cache


class DatabaseSettings(BaseSettings):
    """Database connection settings."""
    model_config = SettingsConfigDict(env_prefix="DB_")
    
    host: str = "localhost"
    port: int = 5432
    user: str = "ai_platform"
    password: str = "ai_platform_secret"
    database: str = "ai_platform"
    
    @property
    def url(self) -> str:
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


class RedisSettings(BaseSettings):
    """Redis connection settings."""
    model_config = SettingsConfigDict(env_prefix="REDIS_")
    
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: Optional[str] = None


class LLMSettings(BaseSettings):
    """LLM provider settings."""
    model_config = SettingsConfigDict(env_prefix="LLM_")
    
    provider: str = "openai"  # openai, azure, anthropic, etc.
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    default_model: str = "gpt-4-turbo-preview"
    temperature: float = 0.7
    max_tokens: int = 2000


class IntegrationSettings(BaseSettings):
    """External integration settings."""
    model_config = SettingsConfigDict(env_prefix="INTEGRATION_")
    
    jira_base_url: Optional[str] = None
    jira_api_token: Optional[str] = None
    jira_email: Optional[str] = None
    
    confluence_base_url: Optional[str] = None
    confluence_api_token: Optional[str] = None
    
    teams_webhook_url: Optional[str] = None


class SecuritySettings(BaseSettings):
    """Security and authentication settings."""
    model_config = SettingsConfigDict(env_prefix="SECURITY_")
    
    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    encryption_key: str = "change-me-in-production"


class Settings(BaseSettings):
    """Main application settings combining all configuration sections."""
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8",
        extra="ignore"  # Ignore extra environment variables
    )
    
    app_name: str = "Enterprise AI Agent Platform"
    debug: bool = False
    environment: str = "development"  # development, staging, production
    
    database: DatabaseSettings = DatabaseSettings()
    redis: RedisSettings = RedisSettings()
    llm: LLMSettings = LLMSettings()
    integrations: IntegrationSettings = IntegrationSettings()
    security: SecuritySettings = SecuritySettings()
    
    # Convenience properties for direct access
    @property
    def JIRA_URL(self) -> Optional[str]:
        return self.integrations.jira_base_url
    
    @property
    def JIRA_EMAIL(self) -> Optional[str]:
        return self.integrations.jira_email
    
    @property
    def JIRA_API_TOKEN(self) -> Optional[str]:
        return self.integrations.jira_api_token


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()
