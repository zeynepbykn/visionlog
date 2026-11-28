"""PostgreSQL veritabanı bağlantı yönetimi."""

import os
import psycopg
from dotenv import load_dotenv

# backend/.env dosyasını okuyup ortam değişkenlerine (os.getenv) yükler
load_dotenv()


def get_connection():
    """PostgreSQL bağlantısı açar ve döndürür.

    Önce ekip standardı olan DATABASE_URL değişkenine bakar.
    Yoksa DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD ile bağlanır.
    """
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return psycopg.connect(database_url, options="-c client_encoding=UTF8")

    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "visionlog_dev"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        options="-c client_encoding=UTF8",
    )