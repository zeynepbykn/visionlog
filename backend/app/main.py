from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from db.database import get_connection
from schemas.isletme import IsletmeCreate

app = FastAPI(title="VisionLog API")

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "API is running"}

@app.post("/isletmeler/")
def create_isletme(isletme: IsletmeCreate):
    try:
        conn = get_connection()#PostgreSQL kapısını açıyoruz.
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO isletmeler (isim) VALUES (%s) RETURNING id, isim, kayit_tarihi;",
            (isletme.isim,) # %s kod koruma sağlar 
            #"Bu %s yerine gelecek olan şey sadece saf bir veridir, içinde SQL komutları
            #  yazsa bile onu asla çalıştırılabilir bir kod olarak okuma.
        )
        
        yeni_isletme = cursor.fetchone()
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return {
            "mesaj": "İşletme başarıyla eklendi",
            "veri": {
                "id": yeni_isletme[0],
                "isim": yeni_isletme[1],
                "kayit_tarihi": yeni_isletme[2]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))