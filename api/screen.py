import json, os, sys
from http.server import BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from radar.screener import analyze

class handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        try:
            n = min(int(self.headers.get("Content-Length", 0)), 50000)
            body = json.loads(self.rfile.read(n) or b"{}")
            self._send(200, analyze(body.get("captions", []), body.get("views"), body.get("bio", "")))
        except Exception as e:
            self._send(400, {"error": str(e)[:200]})
