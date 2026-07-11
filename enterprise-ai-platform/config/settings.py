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
    password: str  # Required - no default for security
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
    
    jwt_secret_key: str  # Required - no default for security
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    encryption_key: str  # Required - no default for security
    
    @classmethod
    def validate_security(cls, values):
        """Validate that security keys are not using insecure defaults."""
        jwt_key = values.get('jwt_secret_key', '')
        encryption_key = values.get('encryption_key', '')
        
        if jwt_key in ['change-me-in-production', 'secret', '']:
            raise ValueError("JWT_SECRET_KEY must be set to a secure value in production")
        if encryption_key in ['change-me-in-production', 'secret', '']:
            raise ValueError("ENCRYPTION_KEY must be set to a secure value in production")
        if len(jwt_key) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters long")
        if len(encryption_key) < 32:
            raise ValueError("ENCRYPTION_KEY must be at least 32 characters long")
        
        return values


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
