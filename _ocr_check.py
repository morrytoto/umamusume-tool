# -*- coding: utf-8 -*-
"""Windows 內建 OCR 語言包檢查（公版只支援繁體中文 zh-Hant-TW）。"""
import os
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
_NO_WIN = 0x08000000 if os.name == "nt" else 0
_CACHE = None


def _ps_exe():
    p = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                     r"System32\WindowsPowerShell\v1.0\powershell.exe")
    return p if os.path.exists(p) else "powershell.exe"


def detect(force=False):
    global _CACHE
    if _CACHE is not None and not force:
        return _CACHE
    ps = os.path.join(BASE, "_ocr_check.ps1")
    try:
        r = subprocess.run([_ps_exe(), "-NoProfile", "-ExecutionPolicy", "Bypass",
                            "-File", ps, "-Check"], capture_output=True, timeout=25,
                           creationflags=_NO_WIN)
        out = (r.stdout or b"").decode("utf-8", "ignore").strip()
        available = (r.returncode == 0 and out.startswith("OK"))
    except Exception as e:
        _CACHE = {"ok": True, "available": False, "language": "zh-Hant-TW",
                  "message": "無法偵測 Windows OCR：" + str(e)}
        return _CACHE
    if available:
        _CACHE = {"ok": True, "available": True, "language": "zh-Hant-TW",
                  "message": "Windows 繁體中文 OCR 已可用"}
    else:
        _CACHE = {"ok": True, "available": False, "language": "zh-Hant-TW",
                  "message": "未安裝 Windows 繁體中文 OCR 語言包（zh-Hant-TW）；OCR 功能不可用，仍可直接用搜尋手動新增資料。請參考 docs/OCR.md。"}
    return _CACHE


def is_available():
    return bool(detect().get("available"))


def status():
    return detect()


if __name__ == "__main__":
    import sys
    st = status()
    print(st.get("message", ""))
    sys.exit(0 if st.get("available") else 3)
