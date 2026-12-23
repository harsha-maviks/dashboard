import os


def get_database_url() -> str:
    return os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/scrum_db",
    )


DATABASE_URL: str = get_database_url()