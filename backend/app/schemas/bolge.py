from pydantic import BaseModel
from typing import List
#Python'un yerleşik typing kütüphanesinden
#  List yapısını kullanarak, iç içe geçmiş 
# ondalıklı sayı (float) listesi beklediğimizi belirtiyoruz. 
#yani koordinat formatını garantiliyoruz 
class BolgeCreate(BaseModel):
    video_id: int
    isim: str
    koordinatlar: List[List[float]]