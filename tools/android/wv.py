"""Подключение к WebView мини-приложения в Telegram (Android) по DevTools Protocol."""
import asyncio, base64, json, subprocess, sys, time
import aiohttp
_src = open(r"C:/Users/PC/Downloads/physics-bot/tools/ui_sweep/sweep.py", encoding="utf-8").read()
CHECK = _src.split('CHECK = r"""', 1)[1].split('"""', 1)[0]  # проверки вёрстки из ui_sweep (без запуска самого обхода)
ADB = r"C:/Android/sdk/platform-tools/adb.exe"
OUT = r"C:/Android/run/"

def socket_name():
    s = subprocess.run([ADB, "shell", "cat", "/proc/net/unix"], capture_output=True, text=True).stdout
    names = sorted(set(w for w in s.split() if w.startswith("@webview_devtools_remote_")))
    return names[-1][1:] if names else None

class WV:
    async def connect(self):
        name = socket_name()
        subprocess.run([ADB, "forward", "tcp:9444", f"localabstract:{name}"], capture_output=True)
        self.s = aiohttp.ClientSession()
        tabs = await (await self.s.get("http://127.0.0.1:9444/json")).json()
        page = [t for t in tabs if t["type"] == "page" and "physics112" in t["url"]][0]
        self.ws = await self.s.ws_connect(page["webSocketDebuggerUrl"], max_msg_size=0)
        self.n = 0; self.events = []
        await self.cmd("Runtime.enable"); await self.cmd("Log.enable"); await self.cmd("Page.enable")
    async def cmd(self, method, **params):
        self.n += 1; i = self.n
        await self.ws.send_json({"id": i, "method": method, "params": params})
        while True:
            m = await self.ws.receive_json()
            if m.get("id") == i:
                if "error" in m: raise RuntimeError(m["error"])
                return m.get("result", {})
            meth = m.get("method", "")
            if meth == "Runtime.exceptionThrown":
                d = m["params"]["exceptionDetails"]
                self.events.append("JS-EXC " + (d.get("exception", {}).get("description") or d.get("text", ""))[:200])
            elif meth == "Runtime.consoleAPICalled" and m["params"]["type"] in ("error", "warning"):
                self.events.append("CONSOLE-" + m["params"]["type"] + " " + " ".join(str(a.get("value", a.get("description", ""))) for a in m["params"]["args"])[:200])
            elif meth == "Log.entryAdded" and m["params"]["entry"]["level"] in ("error",):
                e = m["params"]["entry"]; self.events.append("LOG " + e.get("text", "")[:160] + " " + e.get("url", "")[:80])
    async def js(self, expr):
        r = await self.cmd("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r: return "JSERR " + json.dumps(r["exceptionDetails"])[:300]
        return r["result"].get("value")
    async def pump(self, sec):
        """Подождать, принимая события (ошибки JS) в это время."""
        end = time.time() + sec
        while time.time() < end:
            try:
                m = await asyncio.wait_for(self.ws.receive_json(), timeout=max(0.05, end - time.time()))
            except asyncio.TimeoutError:
                break
            meth = m.get("method", "")
            if meth == "Runtime.exceptionThrown":
                d = m["params"]["exceptionDetails"]
                self.events.append("JS-EXC " + (d.get("exception", {}).get("description") or d.get("text", ""))[:200])
            elif meth == "Runtime.consoleAPICalled" and m["params"]["type"] == "error":
                self.events.append("CONSOLE-error " + " ".join(str(a.get("value", a.get("description", ""))) for a in m["params"]["args"])[:200])
            elif meth == "Log.entryAdded" and m["params"]["entry"]["level"] == "error":
                e = m["params"]["entry"]; self.events.append("LOG " + e.get("text", "")[:160] + " " + e.get("url", "")[:80])
    async def click(self, sel=None, text=None, nth=0):
        """Клик по CSS-селектору или по видимому элементу с текстом (кнопки, строки меню)."""
        if text is not None:
            expr = ("(t => { const els = [...document.querySelectorAll('button, .menu-btn, .row-btn, [data-sec], [data-sim], [data-go], [data-var], [data-deck], .chip, .opt, a, label, nav *')]"
                    ".filter(x => x.offsetParent && x.innerText && x.innerText.includes(t)); const e = els[%d]; if (!e) return false; e.scrollIntoView({block:'center'}); e.click(); return true; })(%s)" % (nth, json.dumps(text)))
        else:
            expr = "(() => { const els = document.querySelectorAll(%s); const e = els[%d]; if (!e) return false; e.scrollIntoView({block:'center'}); e.click(); return true; })()" % (json.dumps(sel), nth)
        return await self.js(expr)
    async def check(self):
        return await self.js(CHECK)
    async def screen_text(self, n=300):
        return await self.js(f"(document.getElementById('screen')||document.body).innerText.slice(0,{n})")
    def shot(self, name):
        raw = subprocess.run([ADB, "exec-out", "screencap", "-p"], capture_output=True).stdout
        p = OUT + name + ".png"; open(p, "wb").write(raw)
        from PIL import Image
        Image.open(p).resize((432, 960)).save(OUT + name + "_s.png")
        return OUT + name + "_s.png"
