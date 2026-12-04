"""Konsol ve JSON rapor üretim fonksiyonlarını içerir."""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from .modeller import Kitap


def gecikenleri_yazdir(kayitlar: list[dict[str, object]], atlanan_satir: int) -> None:
    """Geciken ödünç kayıtlarını konsola yazdırır."""
    if atlanan_satir > 0:
        print(f"Uyarı: {atlanan_satir} bozuk CSV satırı atlandı.")

    if not kayitlar:
        print("Gecikmiş kitap bulunmuyor.")
        return

    print("\n--- GECİKEN KİTAPLAR ---")
    for k in kayitlar:
        print(
            f"[{k['odunc_id']}] Üye: {k['uye_ad']} ({k['uye_id']}) | "
            f"Kitap: {k['kitap_baslik']} | Gecikme: {k['gecikme_gunu']} gün | "
            f"Ceza: {k['ceza_tl']} TL"
        )


def ceza_yazdir(uye_id: str, uye_ad: str | None, ceza: Decimal, bugun: date) -> None:
    """Tek bir üyenin toplam ceza bilgisini yazdırır."""
    ad_metni = f" ({uye_ad})" if uye_ad else ""
    print(f"Üye {uye_id}{ad_metni} — {bugun.isoformat()} itibarıyla ceza: {ceza:.2f} TL")


def arama_sonucu_yazdir(kitaplar: list[Kitap], anahtar: str) -> None:
    """Kitap arama sonuçlarını konsola yazdırır."""
    if not kitaplar:
        print(f"'{anahtar}' ile eşleşen kitap bulunamadı.")
        return
    print(f"\n--- '{anahtar}' ARAMA SONUÇLARI ---")
    for kitap in kitaplar:
        print(f"[{kitap.kitap_id}] {kitap.baslik} - {kitap.yazar}")


def json_rapor_yaz(
    cikti_yolu: Path,
    bugun: date,
    kayitlar: list[dict[str, object]],
    atlanan_satir: int,
) -> None:
    """Gecikme ve ceza özetini JSON dosyasına yazar."""
    toplam_ceza = sum((Decimal(str(k["ceza_tl"])) for k in kayitlar), Decimal("0.00"))
    veri = {
        "rapor_tarihi": bugun.isoformat(),
        "atlanan_bozuk_satir": atlanan_satir,
        "geciken_adet": len(kayitlar),
        "toplam_ceza_tl": f"{toplam_ceza:.2f}",
        "gecikenler": kayitlar,
    }
    cikti_yolu.parent.mkdir(parents=True, exist_ok=True)
    cikti_yolu.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")