"""Etkileşimli konsol menüsü."""

from datetime import date
from pathlib import Path

from .cekirdek import geciken_oduncleri_bul, kitap_ara, uye_ceza_hesapla
from .rapor import arama_sonucu_yazdir, ceza_yazdir, gecikenleri_yazdir, json_rapor_yaz
from .veri import VeriHatasi, tum_verileri_yukle


def menuyu_calistir(veri_klasoru: Path, bugun: date) -> None:
    """Kullanıcı seçimlerine göre menü döngüsünü çalıştırır."""
    while True:
        print("\n=== KÜTÜPHANE YÖNETİM ARACI ===")
        print("1. Geciken kitapları listele")
        print("2. Üye ceza tutarını hesapla")
        print("3. JSON rapor oluştur")
        print("4. Kitap ara (başlık/yazar)")
        print("0. Çıkış")

        secim = input("Seçiminiz: ").strip()

        if secim == "0":
            print("Çıkış yapılıyor...")
            break

        try:
            yukleme = tum_verileri_yukle(veri_klasoru)
        except VeriHatasi as hata:
            print(f"Veri Hatası: {hata}")
            continue

        if secim == "1":
            kayitlar = geciken_oduncleri_bul(
                yukleme.oduncler, yukleme.uyeler, yukleme.kitaplar, bugun
            )
            gecikenleri_yazdir(kayitlar, yukleme.atlanan_satir)
        elif secim == "2":
            uye_id = input("Üye ID: ").strip()
            ceza = uye_ceza_hesapla(uye_id, yukleme.oduncler, bugun)
            uye = yukleme.uyeler.get(uye_id)
            ceza_yazdir(uye_id, uye.ad if uye else None, ceza, bugun)
        elif secim == "3":
            dosya_adi = input("JSON dosya adı [rapor.json]: ").strip() or "rapor.json"
            kayitlar = geciken_oduncleri_bul(
                yukleme.oduncler, yukleme.uyeler, yukleme.kitaplar, bugun
            )
            json_rapor_yaz(Path(dosya_adi), bugun, kayitlar, yukleme.atlanan_satir)
            print(f"Rapor '{dosya_adi}' dosyasına kaydedildi.")
        elif secim == "4":
            anahtar = input("Aranacak kelime: ").strip()
            sonuclar = kitap_ara(yukleme.kitaplar, anahtar)
            arama_sonucu_yazdir(sonuclar, anahtar)
        else:
            print("Geçersiz seçim. Lütfen 0-4 arasında bir değer girin.")