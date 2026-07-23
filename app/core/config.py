default=["pdf", "jpg", "jpeg", "png", "gif"],
        env="UPLOAD_ALLOWED_EXTENSIONS"
    )
    UPLOAD_PATH: str = Field(default="uploads", env="UPLOAD_PATH")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        env="LOG_FORMAT"
    )
    LOG_FILE: Optional[str] = Field(default=None, env="LOG_FILE")
    LOG_MAX_BYTES: int = Field(default=10 * 1024 * 1024, env="LOG_MAX_BYTES")  # 10MB
    LOG_BACKUP_COUNT: int = Field(default=5, env="LOG_BACKUP_COUNT")
    
    # Audit logging
    AUDIT_LOG_ENABLED: bool = Field(default=True, env="AUDIT_LOG_ENABLED")
    AUDIT_LOG_SENSITIVE_FIELDS: List[str] = Field(
        default=["password", "token", "secret", "key", "pin"],
        env="AUDIT_LOG_SENSITIVE_FIELDS"
    )
    
    # Banking specific
    ACCOUNT_NUMBER_LENGTH: int = Field(default=10, env="ACCOUNT_NUMBER_LENGTH")
    CARD_NUMBER_LENGTH: int = Field(default=16, env="CARD_NUMBER_LENGTH")
    DEFAULT_CURRENCY: str = Field(default="USD", env="DEFAULT_CURRENCY")
    MINIMUM_BALANCE: float = Field(default=0.0, env="MINIMUM_BALANCE")
    DAILY_TRANSFER_LIMIT: float = Field(default=10000.0, env="DAILY_TRANSFER_LIMIT")
    MONTHLY_TRANSFER_LIMIT: float = Field(default=100000.0, env="MONTHLY_TRANSFER_LIMIT")
    
    # KYC settings
    KYC_REQUIRED_DOCUMENTS: List[str] = Field(
        default=["identity", "address", "income"],
        env="KYC_REQUIRED_DOCUMENTS"
    )
    KYC_AUTO_APPROVAL_LIMIT: float = Field(default=1000.0, env="KYC_AUTO_APPROVAL_LIMIT")
    
    # External services
    NOTIFICATION_SERVICE_URL: Optional[str] = Field(default=None, env="NOTIFICATION_SERVICE_URL")
    NOTIFICATION_SERVICE_API_KEY: Optional[str] = Field(default=None, env="NOTIFICATION_SERVICE_API_KEY")
    PAYMENT_GATEWAY_URL: Optional[str] = Field(default=None, env="PAYMENT_GATEWAY_URL")
    PAYMENT_GATEWAY_API_KEY: Optional[str] = Field(default=None, env="PAYMENT_GATEWAY_API_KEY")
    
    # Monitoring and health checks
    HEALTH_CHECK_ENABLED: bool = Field(default=True, env="HEALTH_CHECK_ENABLED")
    METRICS_ENABLED: bool = Field(default=True, env="METRICS_ENABLED")
    
    @validator("CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("CORS_ALLOW_METHODS", pre=True)
    def assemble_cors_methods(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip().upper() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("CORS_ALLOW_HEADERS", pre=True)
    def assemble_cors_headers(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("CORS_EXPOSE_HEADERS", pre=True)
    def assemble_cors_expose_headers(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("CELERY_ACCEPT_CONTENT", pre=True)
    def assemble_celery_accept_content(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("UPLOAD_ALLOWED_EXTENSIONS", pre=True)
    def assemble_upload_extensions(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip().lower() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("KYC_REQUIRED_DOCUMENTS", pre=True)
    def assemble_kyc_documents(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip().lower() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("AUDIT_LOG_SENSITIVE_FIELDS", pre=True)
    def assemble_sensitive_fields(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip().lower() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("LOG_LEVEL")
    def validate_log_level(cls, v: str) -> str:
        valid_levels = ["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Invalid log level. Must be one of: {valid_levels}")
        return v.upper()
    
    @validator("JWT_ALGORITHM")
    def validate_jwt_algorithm(cls, v: str) -> str:
        valid_algorithms = ["HS256", "HS384", "HS512", "RS256", "RS384", "RS512"]
        if v not in valid_algorithms:
            raise ValueError(f"Invalid JWT algorithm. Must be one of: {valid_algorithms}")
        return v
    
    @validator("ENVIRONMENT")
    def validate_environment(cls, v: str) -> str:
        valid_environments = ["development", "testing", "staging", "production"]
        if v.lower() not in valid_environments:
            raise ValueError(f"Invalid environment. Must be one of: {valid_environments}")
        return v.lower()
    
    @validator("BCRYPT_ROUNDS")
    def validate_bcrypt_rounds(cls, v: int) -> int:
        if v < 4 or v > 31:
            raise ValueError("Bcrypt rounds must be between 4 and 31")
        return v
    
    @validator("UPLOAD_MAX_SIZE")
    def validate_upload_max_size(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Upload max size must be positive")
        if v > 100 * 1024 * 1024:  # 100MB
            raise ValueError("Upload max size cannot exceed 100MB")
        return v
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.ENVIRONMENT == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"
    
    @property
    def is_testing(self) -> bool:
        """Check if running in testing environment."""
        return self.ENVIRONMENT == "testing"
    
    @property
    def database_url_sync(self) -> str:
        """Get synchronous database URL."""
        if self.DATABASE_URL.startswith("postgresql+asyncpg://"):
            return self.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
        return self.DATABASE_URL
    
    @property
    def celery_config(self) -> Dict[str, Any]:
        """Get Celery configuration dictionary."""
        return {
            "broker_url": self.CELERY_BROKER_URL,
            "result_backend": self.CELERY_RESULT_BACKEND,
            "task_serializer": self.CELERY_TASK_SERIALIZER,
            "accept_content": self.CELERY_ACCEPT_CONTENT,
            "result_serializer": self.CELERY_RESULT_SERIALIZER,
            "timezone": self.CELERY_TIMEZONE,
            "enable_utc": self.CELERY_ENABLE_UTC,
            "task_track_started": self.CELERY_TASK_TRACK_STARTED,
            "worker_prefetch_multiplier": self.CELERY_WORKER_PREFETCH_MULTIPLIER,
            "task_acks_late": self.CELERY_TASK_ACKS_LATE,
        }
    
    @property
    def redis_config(self) -> Dict[str, Any]:
        """Get Redis configuration dictionary."""
        return {
            "decode_responses": self.REDIS_DECODE_RESPONSES,
            "socket_connect_timeout": self.REDIS_SOCKET_CONNECT_TIMEOUT,
            "socket_keepalive": self.REDIS_SOCKET_KEEPALIVE,
            "health_check_interval": self.REDIS_HEALTH_CHECK_INTERVAL,
        }
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()


# Create a global instance for easy import
settings = get_settings()