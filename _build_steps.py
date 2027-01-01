# -*- coding: utf-8 -*-
"""公版頁面建置流水線（唯一實現）。bat 與本地服務都呼叫這裡。

用法：
    python _build_steps.py full       # 全鏈：由總庫與個人庫重出所有頁面
    python _build_steps.py overview   # 只重出支援卡庫總覽
"""
import os, subprocess, sys, time

BASE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
LOG = os.path.join(BASE, "_build.log")
FLAG = os.path.join(BASE, "_abort.flag")
START = time.time()

STEPS = [
    ("CARDBIND", "-m umalib.card_bind", False),
    ("THUMB", "_gen_thumbs.py", True),
    ("GEN", "_gen_deckbook.py", False),
    ("OVW", "_gen_support_overview.py", False),
    ("TEND", "_gen_tendency.py", False),
    ("HLIB", "_gen_horse_library.py", False),
    ("PARENTS", "_gen_parents.py", False),
    ("GAP", "_gen_gap.py", False),
    ("INH", "_gen_inherit_bor.py", False),
    ("FACTOR", "_gen_factor_score.py", False),
    ("INDEX", "_gen_index.py", False),
]


def _aborted():
    try:
        return os.path.exists(FLAG) and os.stat(FLAG).st_mtime >= START
    except OSError:
        return False


def log(line):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run(kind):
    open(LOG, "a", encoding="utf-8").write("\n[START] %s  kind=%s\n"
                                           % (time.strftime("%Y/%m/%d %H:%M:%S"), kind))
    steps = [("CARDBIND", "-m umalib.card_bind", False),
             ("OVW", "_gen_support_overview.py", False)] if kind == "overview" else STEPS
    blocked = 0
    for tag, script, warn_only in steps:
        if _aborted():
            log("[ABORT] 中止於 %s 之前" % script)
            return 9
        t0 = time.time()
        with open(LOG, "a", encoding="utf-8") as lf:
            cmd = script.split()
            if cmd[0] == "-m":
                argv = [PY, "-m"] + cmd[1:]
            else:
                argv = [PY, os.path.join(BASE, cmd[0])] + cmd[1:]
            p = subprocess.run(argv, cwd=BASE, stdout=lf, stderr=subprocess.STDOUT)
        code = p.returncode
        log("[%s_EXIT] %d   (%.1fs)%s" % (tag, code, time.time() - t0, "   warn-only" if warn_only else ""))
        if code != 0 and not warn_only:
            blocked += 1
    log("[DONE] %s   total %.1fs" % (time.strftime("%Y/%m/%d %H:%M:%S"), time.time() - START))
    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "full"))
