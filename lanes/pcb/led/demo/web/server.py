"""Web page for the LED board: passes button presses to the ESP32-C6 on USB. Python 3 standard library only.
usage: python3 server.py [--port 8137] [--dev '/dev/serial/by-id/usb-Espressif*']
Listens on 127.0.0.1 only; something in front of it does the sign-in. Finds the ESP again by itself after unplugging or flashing."""
import argparse, glob, json, os, pathlib, select, termios, threading, time, tty
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
A = argparse.ArgumentParser(); A.add_argument('--port', type=int, default=8137); A.add_argument('--dev', default='/dev/serial/by-id/usb-Espressif*')
A = A.parse_args(); here = pathlib.Path(__file__).parent
state, seen, fd, lock = {'m': 0, 'p': 1, 'b': 100}, 0.0, None, threading.Lock()

def send(line):
    with lock:
        if fd is None: return False
        try: return os.write(fd, line.encode() + b'\n') > 0
        except OSError: return False

def usb():
    """Keeps the port open, asks for the state every second and reads the answers."""
    global fd, seen
    while True:
        found = sorted(glob.glob(A.dev))
        try: f = os.open(found[0], os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK) if found else None
        except OSError: f = None
        if f is None: time.sleep(1); continue
        try:
            tty.setraw(f); t = termios.tcgetattr(f); t[2] &= ~termios.HUPCL; termios.tcsetattr(f, termios.TCSANOW, t)   # closing the port must not reset the chip
            fd, rest, asked = f, b'', 0
            while True:
                if time.time() - asked > 1:
                    asked = time.time()
                    if not send('?') and not os.path.exists(found[0]): break
                if not select.select([f], [], [], 0.3)[0]: continue
                got = os.read(f, 512)
                if not got: break
                *lines, rest = (rest + got).split(b'\n'); rest = rest[-200:]
                for l in lines:
                    w = l.split()
                    if len(w) == 4 and w[0] == b's' and all(x.isdigit() for x in w[1:]):
                        state.update(m=int(w[1]), p=int(w[2]), b=int(w[3])); seen = time.time()
        except (OSError, termios.error): pass
        with lock: fd = None
        os.close(f); time.sleep(1)

class H(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def out(self, code, body, kind='text/plain', extra=()):
        self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body)))
        for k, v in extra: self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = urlsplit(self.path).path.rsplit('/', 1)[-1]                       # works under any path
        if p in ('', 'index.html'): self.out(200, (here / 'index.html').read_bytes(), 'text/html; charset=utf-8', [('Cache-Control', 'no-cache')])
        elif p == 'music.mp3' and (here / p).exists(): self.out(200, (here / p).read_bytes(), 'audio/mpeg', [('Cache-Control', 'private, max-age=86400')])
        elif p == 'state': self.out(200, json.dumps({**state, 'ok': time.time() - seen < 4}).encode(), 'application/json', [('Cache-Control', 'no-store')])
        else: self.out(404, b'not here')
    def do_POST(self):
        self.rfile.read(min(int(self.headers.get('Content-Length') or 0), 4096))
        u = urlsplit(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try: say = {'set': [f'{k} {int(q[k])}' for k in 'mb' if k in q], 'film': [f"f {int(q.get('ms', 0))}"], 'key': [f"k {int(q.get('d', 0))}"]}[u.path.rsplit('/', 1)[-1]]
        except (KeyError, ValueError): return self.out(400, b'bad request')
        ok = all([send(s) for s in say]); self.out(200 if ok else 503, b'ok' if ok else b'the ESP is not on USB')
    def log_message(self, *a): pass

threading.Thread(target=usb, daemon=True).start()
ThreadingHTTPServer(('127.0.0.1', A.port), H).serve_forever()
