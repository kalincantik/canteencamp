"""Tes memakai database dan folder struk SEMENTARA (database asli tidak tersentuh).
Jalankan:  python -m unittest discover -s tests -t .
"""
import os
import tempfile

_tmp = tempfile.mkdtemp(prefix="kantin_test_")
os.environ["KANTIN_DB"] = os.path.join(_tmp, "uji.db")
os.environ["KANTIN_STRUK"] = os.path.join(_tmp, "struk")
