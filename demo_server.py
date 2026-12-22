"""Demo of the printers dashboard with made-up data. No printers are polled.

    python demo_server.py        then open http://127.0.0.1:8090/  (admin view: /admin/)
"""
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).parent
PAGE = (HERE / "index.html").read_bytes()
STATE = json.loads((HERE / "demo_state.json").read_text(encoding="utf-8"))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/admin/"):
            self._send(200, PAGE, "text/html; charset=utf-8")
        elif path == "/admin":
            self.send_response(301); self.send_header("Location", "/admin/"); self.end_headers()
        elif path == "/api/state":
            now = time.time()
            for p in STATE["printers"]:
                p["checked_at"] = p["read_at"] = now - 4
            STATE["now"] = now
            STATE["last_cycle"] = {**(STATE.get("last_cycle") or {}), "at": now - 4}
            self._send(200, STATE)
        elif path == "/admin/api/printers":
            self._send(200, [{"ip": p["ip"], "name": p["name"], "location": p["location"],
                              "ownership": p.get("ownership", ""), "community": "public"} for p in STATE["printers"]])
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path == "/admin/api/printers/test":
            self._send(200, {"ok": True, "faults": [],
                             "printer": {"online": True, "model": "ECOSYS P3145dn", "serial": "DEMO7K2P9Q", "pages": 48213}})
        else:
            self._send(200, {"ok": True, "message": "Demo mode: nothing was changed."})


if __name__ == "__main__":
    print("Demo dashboard on http://127.0.0.1:8090/")
    ThreadingHTTPServer(("127.0.0.1", 8090), Handler).serve_forever()
