# pip install edge-tts
# python server.py  ->  open http://<your-computer-ip>:8000 on your iPhone (same Wi-Fi)
import asyncio, os, tempfile, edge_tts
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = {"my-MM-NilarNeural", "my-MM-ThihaNeural"}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/tts":
            q = parse_qs(u.query)
            text = q.get("text", [""])[0]
            voice = q.get("voice", ["my-MM-NilarNeural"])[0]
            speed = max(0.8, min(1.2, float(q.get("speed", ["1"])[0])))
            if voice not in VOICES or not text.strip():
                self.send_error(400); return
            rate = f"{round((speed - 1) * 100):+d}%"
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
                path = f.name
            try:
                asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(path))
                data = open(path, "rb").read()
            except Exception as e:
                self.send_error(502, str(e)); return
            finally:
                os.remove(path)
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers(); self.wfile.write(data)
        else:
            data = open(os.path.join(HERE, "index.html"), "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers(); self.wfile.write(data)

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8000))), H).serve_forever()
