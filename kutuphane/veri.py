"""CSV dosyalarını okuyan, doğrulayan ve bozuk satırları temizleyen katman."""

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .modeller import Kitap, Odunc, Uye


class VeriHatasi(Exception):
    """Dosya bulunamadığında veya başlıklar geçersiz olduğunda fırlatılır."""


@dataclass
class YuklemeSonucu:
    """Veri yükleme çıktısını ve atlanan bozuk satır sayısını taşır."""

    uyeler: dict[str, Uye]
    kitaplar: dict[str, Kitap]
    oduncler: list[Odunc]
    atlanan_satir: int


def _baslik_dogrula(okuyucu: csv.DictReader, beklenen: set[str], dosya_adi: str) -> None:
    """CSV başlıklarının beklenen sütunları içerdiğini kontrol eder."""
    if not okuyucu.fieldnames:
        raise VeriHatasi(f"'{dosya_adi}' dosyası boş veya başlıksız.")
    mevcut = {alan.strip() for alan in okuyucu.fieldnames if alan}
    eksik = beklenen - mevcut
    if eksik:
        eksik_liste = ", ".join(sorted(eksik))
        raise VeriHatasi(f"'{dosya_adi}' dosyasında eksik sütun(lar): {eksik_liste}")


def _bool_cevir(deger: str) -> bool:
    """Metin değerini güvenli şekilde booleana çevirir."""
    temiz = deger.strip().lower()
    if temiz in {"1", "true", "evet", "e"}:
        return True
    if temiz in {"0", "false", "hayir", "hayır", "h"}:
        return False
    raise ValueError(f"Geçersiz boolean değeri: {deger}")


def uyeleri_yukle(yol: Path) -> tuple[dict[str, Uye], int]:
    """uyeler.csv dosyasını okur ve bozuk satırları atlar."""
    if not yol.exists():
        raise VeriHatasi(f"Üye dosyası bulunamadı: {yol}")

    uyeler: dict[str, Uye] = {}
    atlanan = 0

    with yol.open("r", encoding="utf-8", newline="") as f:
        okuyucu = csv.DictReader(f)
        _baslik_dogrula(okuyucu, {"uye_id", "ad"}, yol.name)
        for satir in okuyucu:
            try:
                uye_id = (satir.get("uye_id") or "").strip()
                ad = (satir.get("ad") or "").strip()
                if not uye_id or not ad:
                    raise ValueError("Boş alan")
                uyeler[uye_id] = Uye(uye_id=uye_id, ad=ad)
            except (ValueError, TypeError):
                atlanan += 1

    return uyeler, atlanan


def kitaplari_yukle(yol: Path) -> tuple[dict[str, Kitap], int]:
    """kitaplar.csv dosyasını okur ve bozuk satırları atlar."""
    if not yol.exists():
        raise VeriHatasi(f"Kitap dosyası bulunamadı: {yol}")

    kitaplar: dict[str, Kitap] = {}
    atlanan = 0

    with yol.open("r", encoding="utf-8", newline="") as f:
        okuyucu = csv.DictReader(f)
        _baslik_dogrula(okuyucu, {"kitap_id", "baslik", "yazar"}, yol.name)
        for satir in okuyucu:
            try:
                kitap_id = (satir.get("kitap_id") or "").strip()
                baslik = (satir.get("baslik") or "").strip()
                yazar = (satir.get("yazar") or "").strip()
                if not kitap_id or not baslik or not yazar:
                    raise ValueError("Boş alan")
                kitaplar[kitap_id] = Kitap(kitap_id=kitap_id, baslik=baslik, yazar=yazar)
            except (ValueError, TypeError):
                atlanan += 1

    return kitaplar, atlanan


def oduncleri_yukle(yol: Path) -> tuple[list[Odunc], int]:
    """oduncler.csv dosyasını okur; hatalı tarih veya alan içeren satırları atlar."""
    if not yol.exists():
        raise VeriHatasi(f"Ödünç dosyası bulunamadı: {yol}")

    oduncler: list[Odunc] = []
    atlanan = 0

    with yol.open("r", encoding="utf-8", newline="") as f:
        okuyucu = csv.DictReader(f)
        _baslik_dogrula(
            okuyucu,
            {"odunc_id", "uye_id", "kitap_id", "alis_tarihi", "iade_edildi"},
            yol.name,
        )
        for satir in okuyucu:
            try:
                odunc_id = (satir.get("odunc_id") or "").strip()
                uye_id = (satir.get("uye_id") or "").strip()
                kitap_id = (satir.get("kitap_id") or "").strip()
                tarih_metni = (satir.get("alis_tarihi") or "").strip()
                iade_metni = (satir.get("iade_edildi") or "").strip()

                if not all([odunc_id, uye_id, kitap_id, tarih_metni, iade_metni]):
                    raise ValueError("Boş alan")

                alis_tarihi = date.fromisoformat(tarih_metni)
                iade_edildi = _bool_cevir(iade_metni)

                oduncler.append(
                    Odunc(
                        odunc_id=odunc_id,
                        uye_id=uye_id,
                        kitap_id=kitap_id,
                        alis_tarihi=alis_tarihi,
                        iade_edildi=iade_edildi,
                    )
                )
            except (ValueError, TypeError):
                atlanan += 1

    return oduncler, atlanan


def tum_verileri_yukle(veri_klasoru: Path) -> YuklemeSonucu:
    """Üye, kitap ve ödünç CSV dosyalarını birlikte yükler."""
    uyeler, atlanan_uye = uyeleri_yukle(veri_klasoru / "uyeler.csv")
    kitaplar, atlanan_kitap = kitaplari_yukle(veri_klasoru / "kitaplar.csv")
    oduncler, atlanan_odunc = oduncleri_yukle(veri_klasoru / "oduncler.csv")

    return YuklemeSonucu(
        uyeler=uyeler,
        kitaplar=kitaplar,
        oduncler=oduncler,
        atlanan_satir=atlanan_uye + atlanan_kitap + atlanan_odunc,
    )