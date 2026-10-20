"""Runtime configuration loaded from the environment."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Settings required to connect to the canonical PostgreSQL database."""

    database_url: str

    @classmethod
    def from_environment(cls) -> "Settings":
        """Load database configuration without relying on an environment file."""
        database_url = os.getenv("AME_DATABASE_URL")
        if not database_url:
            raise ValueError("AME_DATABASE_URL must be set")
        if not database_url.startswith(("postgresql://", "postgresql+psycopg://")):
            raise ValueError("AME_DATABASE_URL must be a PostgreSQL URL")
        return cls(database_url=database_url)
