"""Управление эмулятором через adb: скриншот, дерево элементов, тап по тексту, прокрутка."""
import re, subprocess, sys, time
from PIL import Image
ADB = r"C:/Android/sdk/platform-tools/adb.exe"
OUT = r"C:/Android/run/"
def sh(*a, text=True):
    return subprocess.run([ADB, *a], capture_output=True, text=text, encoding="utf-8" if text else None).stdout
def shot(name, half=True):
    raw = subprocess.run([ADB, "exec-out", "screencap", "-p"], capture_output=True).stdout
    p = OUT + name + ".png"; open(p, "wb").write(raw)
    if half: Image.open(p).resize((540, 1200)).save(OUT + name + "_s.png")
    return p
def nodes():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    x = sh("shell", "cat", "/sdcard/ui.xml")
    out = []
    for m in re.finditer(r'<node [^>]*?text="([^"]*)"[^>]*?content-desc="([^"]*)"[^>]*?clickable="(\w+)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', x):
        t, d, c, x0, y0, x1, y1 = m.groups()
        lab = (t or d).strip()
        if lab: out.append((lab, int(x0), int(y0), int(x1), int(y1), c == "true"))
    return out
def tap(x, y): sh("shell", "input", "tap", str(int(x)), str(int(y)))
def tap_text(s, nth=0, exact=False):
    hits = [n for n in nodes() if (n[0] == s if exact else s in n[0])]
    if len(hits) <= nth: return False
    _, x0, y0, x1, y1, _ = hits[nth]; tap((x0 + x1) / 2, (y0 + y1) / 2); return True
def swipe_up(d=900): sh("shell", "input", "swipe", "540", "1800", "540", str(1800 - d), "350")
def swipe_down(d=900): sh("shell", "input", "swipe", "540", "900", "540", str(900 + d), "350")
def back(): sh("shell", "input", "keyevent", "KEYCODE_BACK")
def typ(s): sh("shell", "input", "text", s.replace(" ", "%s"))
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "nodes":
        for n in nodes(): print(n)
    elif cmd == "shot": shot(sys.argv[2])
