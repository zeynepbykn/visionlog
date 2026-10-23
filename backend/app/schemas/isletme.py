from pydantic import BaseModel
#Pydantic kütüphanesinin BaseModel yapısını kullanarak sisteme "Gelen istekte sadece metin (string) formatında bir 'isim' ara, kurala uymayanı doğrudan reddet" komutunu veriyoruz.
class IsletmeCreate(BaseModel):
    isim: str