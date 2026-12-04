"""Gecikme, ceza ve arama gibi saf iş mantığı fonksiyonlarını içerir."""

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from .modeller import Kitap, Odunc, Uye

GUN_LIMITI = 14
GUNLUK_CEZA = Decimal("2.50")
KURS_BIRIMI = Decimal("0.01")


def gecikme_gunu_hesapla(
    alis_tarihi: date,
    bugun: date,
    gun_limiti: int = GUN_LIMITI,
) -> int:
    """Alış tarihinden itibaren limit aşımı gün sayısını döndürür."""
    if gun_limiti < 0:
        raise ValueError("Gün limiti negatif olamaz.")
    gecen_gun = (bugun - alis_tarihi).days
    return max(0, gecen_gun - gun_limiti)


def ceza_hesapla(
    gecikme_gunu: int,
    gunluk_ceza: Decimal = GUNLUK_CEZA,
) -> Decimal:
    """Gecikme gününe karşılık gelen TL ceza tutarını 2 ondalık basamakla döndürür."""
    if gecikme_gunu < 0:
        raise ValueError("Gecikme günü negatif olamaz.")
    if gunluk_ceza < Decimal("0"):
        raise ValueError("Günlük ceza negatif olamaz.")
    ham_tutar = Decimal(gecikme_gunu) * gunluk_ceza
    return ham_tutar.quantize(KURS_BIRIMI, rounding=ROUND_HALF_UP)


def uye_ceza_hesapla(
    uye_id: str,
    oduncler: list[Odunc],
    bugun: date,
    gun_limiti: int = GUN_LIMITI,
    gunluk_ceza: Decimal = GUNLUK_CEZA,
) -> Decimal:
    """Belirli bir üyenin iade edilmemiş ödünçleri için toplam cezayı hesaplar."""
    toplam = Decimal("0.00")
    for odunc in oduncler:
        if odunc.uye_id == uye_id and not odunc.iade_edildi:
            gecikme = gecikme_gunu_hesapla(odunc.alis_tarihi, bugun, gun_limiti)
            toplam += ceza_hesapla(gecikme, gunluk_ceza)
    return toplam.quantize(KURS_BIRIMI, rounding=ROUND_HALF_UP)


def geciken_oduncleri_bul(
    oduncler: list[Odunc],
    uyeler: dict[str, Uye],
    kitaplar: dict[str, Kitap],
    bugun: date,
    gun_limiti: int = GUN_LIMITI,
    gunluk_ceza: Decimal = GUNLUK_CEZA,
) -> list[dict[str, object]]:
    """İade edilmemiş ve süresi geçmiş ödünç kayıtlarını detaylarıyla döndürür."""
    kayitlar: list[dict[str, object]] = []
    for odunc in oduncler:
        if odunc.iade_edildi:
            continue
        gecikme = gecikme_gunu_hesapla(odunc.alis_tarihi, bugun, gun_limiti)
        if gecikme > 0:
            ceza = ceza_hesapla(gecikme, gunluk_ceza)
            uye = uyeler.get(odunc.uye_id)
            kitap = kitaplar.get(odunc.kitap_id)
            kayitlar.append(
                {
                    "odunc_id": odunc.odunc_id,
                    "uye_id": odunc.uye_id,
                    "uye_ad": uye.ad if uye else "Bilinmeyen Üye",
                    "kitap_id": odunc.kitap_id,
                    "kitap_baslik": kitap.baslik if kitap else "Bilinmeyen Kitap",
                    "gecikme_gunu": gecikme,
                    "ceza_tl": f"{ceza:.2f}",
                }
            )
    return kayitlar


def kitap_ara(kitaplar: dict[str, Kitap], anahtar: str) -> list[Kitap]:
    """Başlık veya yazar içinde büyük/küçük harf duyarsız arama yapar (Serbest Ek)."""
    temiz = anahtar.strip().lower()
    if not temiz:
        return []
    return [
        kitap
        for kitap in kitaplar.values()
        if temiz in kitap.baslik.lower() or temiz in kitap.yazar.lower()
    ]