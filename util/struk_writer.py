"""<<util>> StrukWriter - menulis struk ke file .txt (sesuai batasan di PPT)."""
import os
from interface.idapat_dicetak import IDapatDicetak

STRUK_DIR = os.environ.get("KANTIN_STRUK", os.path.join(os.path.dirname(os.path.dirname(__file__)), "struk"))


class StrukWriter:
    def cetak_ke_file(self, objek: IDapatDicetak, lokasi: str = STRUK_DIR) -> bool:
        try:
            os.makedirs(lokasi, exist_ok=True)
            with open(os.path.join(lokasi, objek.nama_berkas()), "w", encoding="utf-8") as f:
                f.write(objek.ke_teks())
            return True
        except OSError as e:
            print(e)
            return False
