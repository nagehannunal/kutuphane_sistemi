# kutuphane_sistemi

## Proje Yapısı

* `kutuphane/modeller.py`: `Uye`, `Kitap` ve `Odunc` veri sınıflarını tutar[cite: 1, 2].
* `kutuphane/cekirdek.py`: Gecikme günü, ceza tutarı (`Decimal`) ve arama gibi saf iş mantığı fonksiyonlarını içerir[cite: 1, 2].
* `kutuphane/veri.py`: CSV dosyalarını okur, başlıkları doğrular ve bozuk satırları atlayarak sayar[cite: 1, 2].
* `kutuphane/rapor.py`: Geciken kayıtları, ceza bilgisini ve JSON raporunu üretir[cite: 1, 2].
* `kutuphane/menu.py`: Etkileşimli menü döngüsünü çalıştırır[cite: 1].
* `kutuphane/__main__.py`: `argparse` ile komut satırı argümanlarını işler veya menü modunu açar[cite: 1].
* `tests/test_kutuphane.py`: Çekirdek hesaplamalar, hata durumları ve bozuk CSV satırları için `pytest` testlerini barındırır[cite: 2].

## Kullanım Komutları

Testleri çalıştırmak için:

```bash
python -m pytest -q
```

Komut satırı (CLI) örnekleri:

```bash
python -m kutuphane --gecikenler --bugun 2026-12-04
python -m kutuphane --ceza 001 --bugun 2026-12-04
python -m kutuphane --json rapor.json --bugun 2026-12-04
```

Etkileşimli menü modunu açmak için:

```bash
python -m kutuphane
```
