"""Мини-драйвер Chrome через DevTools Protocol (aiohttp): открыть, выполнить JS, кликнуть, снять скриншот."""
import asyncio, base64, json, os, subprocess, sys, tempfile, time
import aiohttp
CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
PORT = int(os.environ.get("CDP_PORT", 9333))   # разные порты — можно запускать проверки параллельно
OUT = os.path.join(tempfile.gettempdir(), "ui_sweep_shots")
os.makedirs(OUT, exist_ok=True)

class Browser:
    async def start(self, w=400, h=860, port=PORT):
        self.proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", f"--remote-debugging-port={port}",
                                      f"--user-data-dir={tempfile.mkdtemp()}", f"--window-size={w},{h}", "--hide-scrollbars", "about:blank"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.s = aiohttp.ClientSession()
        for _ in range(50):
            try:
                tabs = await (await self.s.get(f"http://127.0.0.1:{port}/json")).json(); break
            except Exception: await asyncio.sleep(0.2)
        page = [t for t in tabs if t["type"] == "page"][0]
        self.ws = await self.s.ws_connect(page["webSocketDebuggerUrl"], max_msg_size=0)
        self.n = 0
        await self.cmd("Page.enable"); await self.cmd("Runtime.enable")
        await self.cmd("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=True)
    async def cmd(self, method, **params):
        self.n += 1; i = self.n
        await self.ws.send_json({"id": i, "method": method, "params": params})
        while True:
            m = await self.ws.receive_json()
            if m.get("id") == i:
                if "error" in m: raise RuntimeError(m["error"])
                return m.get("result", {})
    async def goto(self, url, wait=2.5):
        await self.cmd("Page.navigate", url=url); await asyncio.sleep(wait)
    async def js(self, expr):
        r = await self.cmd("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r: return "JSERR " + json.dumps(r["exceptionDetails"])[:300]
        return r["result"].get("value")
    async def click_text(self, text, sel="button, a, .menu-btn, [data-go], [data-sim], .chip, label", wait=1.2):
        ok = await self.js(f"""(() => {{ const els=[...document.querySelectorAll({json.dumps(sel)})].filter(e=>e.offsetParent!==null && e.innerText.includes({json.dumps(text)}));
          if(!els.length) return false; els[0].scrollIntoView({{block:'center'}}); els[0].click(); return true; }})()""")
        await asyncio.sleep(wait); return ok
    async def text(self):
        return await self.js("document.getElementById('screen') ? document.getElementById('screen').innerText : document.body.innerText")
    async def shot(self, name, full=False):
        if full:
            h = await self.js("Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")
            await self.cmd("Emulation.setDeviceMetricsOverride", width=400, height=min(int(h), 6000), deviceScaleFactor=1, mobile=True)
            await asyncio.sleep(0.4)
        r = await self.cmd("Page.captureScreenshot", format="png")
        if full: await self.cmd("Emulation.setDeviceMetricsOverride", width=400, height=860, deviceScaleFactor=1, mobile=True)
        p = os.path.join(OUT, name + ".png"); open(p, "wb").write(base64.b64decode(r["data"])); return p
    async def events(self):
        return await self.js("JSON.stringify({alerts: window.__alerts, events: window.__events})")
    async def close(self):
        await self.ws.close(); await self.s.close(); self.proc.kill()

async def clickables(b):
    return await b.js("""[...document.querySelectorAll('button, [data-go], [data-sim], [data-sec], .opt, a')].filter(e=>e.offsetParent!==null).map(e=>(e.className+'|'+e.innerText.replace(/\\s+/g,' ').slice(0,50))).slice(0,60)""")
