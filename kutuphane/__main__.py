"""Komut satırı giriş noktası (`python -m kutuphane`)."""

import argparse
import sys
from datetime import date
from pathlib import Path

from .cekirdek import geciken_oduncleri_bul, uye_ceza_hesapla
from .menu import menuyu_calistir
from .rapor import ceza_yazdir, gecikenleri_yazdir, json_rapor_yaz
from .veri import VeriHatasi, tum_verileri_yukle


def _tarih_cozumle(tarih_metni: str | None) -> date:
    """Tarih argümanını YYYY-AA-GG formatında ayrıştırır."""
    if not tarih_metni:
        return date.today()
    try:
        return date.fromisoformat(tarih_metni)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"Geçersiz tarih formatı '{tarih_metni}'. Beklenen: YYYY-AA-GG"
        ) from exc


def main(argv: list[str] | None = None) -> int:
    """CLI argümanlarını işler ve ilgili akışı başlatır."""
    parser = argparse.ArgumentParser(prog="kutuphane", description="Kütüphane Yönetim Aracı")
    parser.add_argument(
        "--veri-dir",
        type=Path,
        default=Path("data"),
        help="CSV dosyalarının bulunduğu klasör (varsayılan: data)",
    )
    parser.add_argument(
        "--bugun",
        type=str,
        default=None,
        help="Referans tarih (YYYY-AA-GG)",
    )
    parser.add_argument(
        "--gecikenler",
        action="store_true",
        help="Gecikmiş ödünç kayıtlarını listeler",
    )
    parser.add_argument(
        "--ceza",
        metavar="UYE_ID",
        type=str,
        default=None,
        help="Belirtilen üyenin toplam cezasını (TL) hesaplar",
    )
    parser.add_argument(
        "--json",
        metavar="DOSYA",
        type=Path,
        default=None,
        help="Gecikme ve ceza raporunu JSON dosyasına yazar",
    )

    args = parser.parse_args(argv)

    try:
        bugun = _tarih_cozumle(args.bugun)
    except argparse.ArgumentTypeError as hata:
        print(f"Argüman Hatası: {hata}", file=sys.stderr)
        return 2

    if not args.gecikenler and args.ceza is None and args.json is None:
        menuyu_calistir(args.veri_dir, bugun)
        return 0

    try:
        yukleme = tum_verileri_yukle(args.veri_dir)
    except VeriHatasi as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1

    kayitlar = geciken_oduncleri_bul(
        yukleme.oduncler, yukleme.uyeler, yukleme.kitaplar, bugun
    )

    if args.gecikenler:
        gecikenleri_yazdir(kayitlar, yukleme.atlanan_satir)

    if args.ceza is not None:
        ceza = uye_ceza_hesapla(args.ceza, yukleme.oduncler, bugun)
        uye = yukleme.uyeler.get(args.ceza)
        ceza_yazdir(args.ceza, uye.ad if uye else None, ceza, bugun)

    if args.json is not None:
        json_rapor_yaz(args.json, bugun, kayitlar, yukleme.atlanan_satir)
        print(f"JSON rapor yazıldı: {args.json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())