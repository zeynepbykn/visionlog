import os
import shutil
import json
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from db.database import get_connection
from schemas.isletme import IsletmeCreate

# Yüklenen videoların kaydedileceği fiziksel klasörü belirliyoruz
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True) # Klasör yoksa otomatik oluşturur

app = FastAPI(title="VisionLog API")

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "API is running"}

@app.post("/isletmeler/")
def create_isletme(isletme: IsletmeCreate):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO isletmeler (isim) VALUES (%s) RETURNING id, isim, kayit_tarihi;",
            (isletme.isim,)
            # %s kod koruma sağlar   
            #"Bu %s yerine gelecek olan şey sadece saf bir veridir, içinde SQL komutları
 #  yazsa bile onu asla çalıştırılabilir bir kod olarak okuma.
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

@app.post("/videolar/yukle/")
def upload_video(isletme_id: int = Form(...), file: UploadFile = File(...)):
    try:
        # 1. Fiziksel dosyayı sunucuya (uploads klasörüne) kaydetme
        dosya_yolu = f"{UPLOAD_DIR}/{file.filename}"
        with open(dosya_yolu, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 2. Dosyanın adresini ve bilgilerini veritabanına yazma
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO videolar (isletme_id, dosya_adi, dosya_yolu) VALUES (%s, %s, %s) RETURNING id, durum, yuklenme_tarihi;",
            (isletme_id, file.filename, dosya_yolu)
        )
        
        yeni_video = cursor.fetchone()
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return {
            "mesaj": "Video başarıyla yüklendi",
            "veri": {
                "id": yeni_video[0],
                "isletme_id": isletme_id,
                "dosya_adi": file.filename,
                "durum": yeni_video[1],
                "yuklenme_tarihi": yeni_video[2]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/bolgeler/")
def create_bolge(bolge: BolgeCreate):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Python listesini PostgreSQL'in anlayacağı JSON formatına çeviriyoruz
        koordinatlar_json = json.dumps(bolge.koordinatlar)
        
        cursor.execute(
            "INSERT INTO bolgeler (video_id, isim, koordinatlar) VALUES (%s, %s, %s) RETURNING id, isim, eklenme_tarihi;",
            (bolge.video_id, bolge.isim, koordinatlar_json)
        )
        
        yeni_bolge = cursor.fetchone()
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return {
            "mesaj": "Bölge başarıyla eklendi",
            "veri": {
                "id": yeni_bolge[0],
                "video_id": bolge.video_id,
                "isim": yeni_bolge[1],
                "eklenme_tarihi": yeni_bolge[2]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))    