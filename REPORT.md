# Həftə 1 · Satış faylının emalı

**Mənaf Əhmədov · M2026201217 · M656a** — Python 3.12.16, Linux

Generator **1 037 423 satış** yaratdı. Xam CSV 44 167 489 baytdır (44,167 MB). `wc -l` 1 037 424 göstərdi, çünki başlıq da sayılır. `head -5` ilə dördüncü satışda `"Bakı, Nərimanov"` dəyərini gördüm. CSV oxuyucusu dırnaq arasındakı vergülü mağaza adının hissəsi sayır və beş sütunu qoruyur. [Mühit və ilk sətirlər](screenshots/01-env.png)

## Vergülün satış cəminə təsiri

3 141 məbləğdə onluq ayırıcı vergül idi. Bu sətirləri buraxanda cəm 34 254 670,04 olurdu. Yalnız `amount` sahəsində vergülü nöqtəyə çevirərək **103 032,66** məbləğini bərpa etdim. Yekun **34 357 702,70** oldu. Generatorun `tracemalloc` piki 69 105 bayt idi. [Generator nəticəsi](screenshots/02-stream.png)

## Formatların müqayisəsi

Eyni təmizlənmiş cədvəldən yazma və Arrow cədvəlinə oxuma vaxtları üç icranın ortasıdır. CSV sətri təmizlənmiş fayla aiddir. İlkin çevirmə ölçüyə daxil deyil. [Ölçmələr](screenshots/03-formats.png)

| Format | MB | Yazma, s | Tam oxuma, s | Yalnız amount, s |
|---|---:|---:|---:|---:|
| CSV | 43,227 | 0,1333 | 0,1433 | 0,0941 |
| JSON Lines | 95,615 | 0,1541 | 0,2066 | 0,1015 |
| Parquet Snappy | 8,662 | 0,0824 | 0,0264 | 0,0054 |
| Parquet Zstd | 5,313 | 0,0874 | 0,0256 | 0,0050 |

**Zstd** ən az yer tutdu və `amount` sütununu CSV-dən təxminən 19 dəfə tez oxudu. Snappy isə 0,005 saniyə tez yazıldı. PyArrow metadatası hər iki Parquet faylında 9 sətir qrupu və seçilmiş sıxışdırma üsulunu təsdiqlədi.

## Aqreqasiya

Hər üsul ayrıca prosesdə üç dəfə işlədi. Vaxta kitabxananın yüklənməsi daxildir. RSS bütün prosesin pik yaddaşının ortasıdır. `tracemalloc` yalnız izlədiyi Python yaddaşını ölçür.

| Üsul | Orta vaxt, s | Orta pik RSS, MiB |
|---|---:|---:|
| Generator | 1,2479 | 10,88 |
| pandas, 50 000 sətirlik bloklar | 0,6743 | 163,10 |
| DuckDB, 2 axın | 0,2654 | 128,44 |

DuckDB ən sürətli, generator ən az yaddaş işlədən üsul oldu. [24 kateqoriya–mağaza cütünün](screenshots/04-compare.png) hər birində üç üsul qəpiyə qədər eyni nəticə verdi.
