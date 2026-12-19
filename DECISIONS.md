# Emal qərarları

| Seçim | Nəzərdən keçirilən alternativ | Ölçməyə əsaslanan səbəb |
|---|---|---|
| CSV-ni `csv.reader` ilə oxumaq | Sətri hər vergüldə bölmək | 260 095 satışda mağaza adı “Bakı, Nərimanov” idi. Sadə bölmə həmin sətrlərə əlavə sütun daxil edərdi. |
| Məbləği normallaşdırıb tam qəpiklə toplamaq | Çevrilməyən məbləğləri atmaq | 3 141 sətri atmaq ümumi satışı 103 032,66 azaldır. |
| Təkrar analiz üçün Parquet Zstd | JSON Lines | Zstd 5,313 MB, JSON Lines 95,615 MB yer tutdu. Tək sütunun oxunması 0,0050 və 0,1015 saniyə çəkdi. |
| Az yaddaş olan mühitdə generator | pandas blokları | 50 000 sətirlik bloklarda belə pandas prosesinin orta pik RSS-i 163,10 MiB, generatorunki 10,88 MiB oldu. |

## Nəticələri yenidən almaq

Linux və Python 3.12 ilə repozitoriyanın kökündə icra edin. Vaxt və yaddaş sistemdən asılıdır.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python gen_w1.py 2026201217
python -m src.stream
python -m src.formats
python -m src.compare
```
