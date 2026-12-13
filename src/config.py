import os

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("POSTGRES_USER", "slpk_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "slpk_password")
DB_NAME = os.getenv("POSTGRES_DB", "slpk_db")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:5432/{DB_NAME}"

API_URL = os.getenv("API_URL", "http://localhost:8000")
