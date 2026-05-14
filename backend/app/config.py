from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:////data/hololink.db"
    cors_origins: str = "http://localhost:3000"
    arm_dof: int = 6
    ik_max_iter: int = 150
    ik_damping: float = 0.05
    ik_tolerance: float = 0.001
    telemetry_buffer_size: int = 500
    synthetic_vision: bool = True

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"


settings = Settings()
