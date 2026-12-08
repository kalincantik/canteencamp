from datetime import datetime


def rupiah(n) -> str:
    return "Rp " + f"{int(n or 0):,}".replace(",", ".")


def angka(n) -> str:
    return f"{int(n or 0):,}".replace(",", ".")


def waktu(s) -> str:
    """'2026-12-05 10:30:00' -> '05-12-2026 10:30'"""
    try:
        return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").strftime("%d-%m-%Y %H:%M")
    except (TypeError, ValueError):
        return s or ""


def sekarang() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
