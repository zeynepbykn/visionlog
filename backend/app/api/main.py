from fastapi import FastAPI
#FastAPI kelimesi bir web sunucusu planıdır. 
# Yanına eklediğimiz () parantezleri bu plandan çalışan, 
# gerçek bir sunucu nesnesi (motoru) üretir. 
# Üretilen bu motora daha sonra görev verebilmek için ona app = yazarak "app" ismini taktık.
app = FastAPI(title="VisionLog API")
#Parantez içi sadece frontendle alakalı herhangi bir kural değil bi nevi görüntü.
@app.get("/health")
def health_check():
    return {"durum": "Sistem Ayakta", "mesaj": "VisionLog API başarıyla çalışıyor"}
#Sistem ayakkta mı (health) kontrolü