import os
import psycopg
from dotenv import load_dotenv

#.env dosyasını bulur ve içindeki şifreleri bilgisayarın hafızasına yükler.
load_dotenv()

def get_connection():
    """
    Veritabanına her işlem yapmak istediğimizde çağıracağımız bağlantı fonksiyonu.
    os.getenv() komutu, .env dosyamızdaki değişkenleri ismine göre bulup getirir.
    """
    conn = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    return conn