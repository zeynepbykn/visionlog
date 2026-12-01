"""Yerel veritabanında giriş hesabı oluşturur; parolayı komut satırında göstermez."""

import argparse
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.auth import hash_password  # noqa: E402
from app.db.database import get_connection  # noqa: E402

ROLES = ("platform_admin", "business_admin", "event_reviewer", "viewer")


def main():
    parser = argparse.ArgumentParser(description="VisionLog yerel kullanıcı oluşturma")
    parser.add_argument("--email", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--role", choices=ROLES, default="business_admin")
    args = parser.parse_args()
    password = getpass.getpass("Parola: ")
    if len(password) < 12:
        parser.error("Parola en az 12 karakter olmalıdır.")
    if password != getpass.getpass("Parola tekrar: "):
        parser.error("Parolalar eşleşmiyor.")
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (email, name, role, password_hash) VALUES (%s, %s, %s, %s)",
                (args.email.strip().lower(), args.name.strip(), args.role, hash_password(password)),
            )
        conn.commit()
    print("Kullanıcı oluşturuldu.")


if __name__ == "__main__":
    main()
