"""Çekirdek hesaplamalar, arama ve bozuk CSV satırları için pytest testleri."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from kutuphane.cekirdek import (
    ceza_hesapla,
    gecikme_gunu_hesapla,
    kitap_ara,
    uye_ceza_hesapla,
)
from kutuphane.modeller import Kitap, Odunc
from kutuphane.veri import VeriHatasi, oduncleri_yukle


@pytest.mark.parametrize(
    ("alis", "bugun", "beklenen_gun"),
    [
        (date(2026, 11, 25), date(2026, 12, 4), 0),   # 9 gün geçti (limit 14)
        (date(2026, 11, 20), date(2026, 12, 4), 0),   # Tam 14 gün geçti
        (date(2026, 11, 17), date(2026, 12, 4), 3),   # 17 gün -> 3 gün gecikme
    ],
)
def test_gecikme_gunu_hesapla(alis: date, bugun: date, beklenen_gun: int) -> None:
    assert gecikme_gunu_hesapla(alis, bugun) == beklenen_gun


@pytest.mark.parametrize(
    ("gecikme", "beklenen_ceza"),
    [
        (0, Decimal("0.00")),
        (1, Decimal("2.50")),
        (4, Decimal("10.00")),
    ],
)
def test_ceza_hesapla(gecikme: int, beklenen_ceza: Decimal) -> None:
    assert ceza_hesapla(gecikme) == beklenen_ceza


@pytest.mark.parametrize("hatali_gun", [-1, -10])
def test_ceza_hesapla_negatif_gun_hata(hatali_gun: int) -> None:
    with pytest.raises(ValueError):
        ceza_hesapla(hatali_gun)


def test_uye_ceza_hesapla_sadece_iade_edilmemis() -> None:
    kayitlar = [
        Odunc("O1", "001", "K1", date(2026, 11, 1), iade_edildi=False),  # 33-14=19 -> 47.50
        Odunc("O2", "001", "K2", date(2026, 11, 1), iade_edildi=True),   # iade edilmiş -> 0.00
    ]
    assert uye_ceza_hesapla("001", kayitlar, date(2026, 12, 4)) == Decimal("47.50")


def test_oduncleri_yukle_bozuk_satirlari_atlar(tmp_path: Path) -> None:
    csv_yolu = tmp_path / "oduncler.csv"
    csv_yolu.write_text(
        "odunc_id,uye_id,kitap_id,alis_tarihi,iade_edildi\n"
        "O1,001,K1,2026-11-10,false\n"
        "O2,001,K2,hatali-tarih,false\n"
        "O3,,K3,2026-11-12,true\n",
        encoding="utf-8",
    )
    oduncler, atlanan = oduncleri_yukle(csv_yolu)
    assert len(oduncler) == 1
    assert atlanan == 2


def test_oduncleri_yukle_eksik_baslik_hata(tmp_path: Path) -> None:
    csv_yolu = tmp_path / "oduncler.csv"
    csv_yolu.write_text("odunc_id,uye_id\nO1,001\n", encoding="utf-8")
    with pytest.raises(VeriHatasi):
        oduncleri_yukle(csv_yolu)


def test_kitap_ara() -> None:
    kitaplar = {
        "K1": Kitap("K1", "Arsen Lüpen Yakalanıyor", "Maurice Leblanc"),
        "K2": Kitap("K2", "Gece Yarısı Kütüphanesi", "Matt Haig"),
    }
    sonuc = kitap_ara(kitaplar, "lüpen")
    assert len(sonuc) == 1
    assert sonuc[0].kitap_id == "K1"