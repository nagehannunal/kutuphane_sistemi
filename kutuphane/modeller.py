"""Kütüphane alan modellerini tanımlar."""

from dataclasses import dataclass
from datetime import date


@dataclass
class Uye:
    """Kütüphane üyesini temsil eder."""

    uye_id: str
    ad: str


@dataclass
class Kitap:
    """Kütüphane kitabını temsil eder."""

    kitap_id: str
    baslik: str
    yazar: str


@dataclass
class Odunc:
    """Ödünç alma kaydını temsil eder."""

    odunc_id: str
    uye_id: str
    kitap_id: str
    alis_tarihi: date
    iade_edildi: bool = False