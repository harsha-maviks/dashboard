import os


def get_database_url() -> str:
    return os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/scrum_db",
    )


DATABASE_URL: str = get_database_url()

JWT_SECRET_KEY: str = os.getenv(
    "JWT_SECRET_KEY",
    "development-secret-key-for-local-use",
)
JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")