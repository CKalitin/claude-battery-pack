"""Web page for the LED board: passes button presses to the ESP32-C6 on USB. Python 3 standard library only.
usage: python3 server.py --bind ADDRESS --port 8137 --serial /dev/serial/by-id/... --host NAME [--host NAME2]
Listens on that one address only, and answers only requests made to it or to a --host name. Writes nothing to disk.
Finds the ESP again by itself after unplugging or flashing. There is no sign-in: bind it to a private network."""
import argparse, glob, json, os, pathlib, select, termios, threading, time, tty
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
A = argparse.ArgumentParser(); A.add_argument('--bind', default='127.0.0.1'); A.add_argument('--port', type=int, default=8137)
A.add_argument('--serial', default='/dev/serial/by-id/usb-Espressif*'); A.add_argument('--host', action='append', default=[])
A = A.parse_args()
if A.bind in ('', '0.0.0.0', '::'): raise SystemExit('give one address, not all of them')
HOSTS = {f'{h}:{A.port}' for h in [A.bind, *A.host]}
FILES = {'': ('index.html', 'text/html; charset=utf-8', 'no-cache'), 'index.html': ('index.html', 'text/html; charset=utf-8', 'no-cache'),
         'music.mp3': ('music.mp3', 'audio/mpeg', 'private, max-age=86400')}
ASK = {('set', 'm'): ('m', 0, 14), ('set', 'b'): ('b', 20, 300), ('film', 'ms'): ('f', 0, 600000), ('key', 'd'): ('k', 0, 3), ('pad', 'p'): ('p', 0, 1000), ('pad', 'q'): ('q', 0, 1000), ('act', 'a'): ('j', 0, 1), ('walk', 'd'): ('h', 0, 2),
       ('sand', 'w'): ('w', 0, 1019591), ('sand', 'l'): ('l', 0, 10), ('sand', 'g'): ('g', 0, 2)}   # all there is: letter, least, most
here = pathlib.Path(__file__).parent
state, seen, fd, lock = {'m': 0, 'p': 1, 'b': 100, 'a': 0, 'c': 0}, 0.0, None, threading.Lock()

def send(line):
    with lock:
        if fd is None: return False
        try: return os.write(fd, line.encode() + b'\n') > 0
        except OSError: return False

def usb():
    """Keeps the port open, asks for the state every second and reads the answers."""
    global fd, seen
    while True:                                                                # DTR and RTS stay as Linux sets them on opening, both on, which does not reset the chip
        found = sorted(glob.glob(A.serial))
        try: f = os.open(found[0], os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK) if found else None
        except OSError: f = None
        if f is None: time.sleep(1); continue
        try:
            tty.setraw(f); t = termios.tcgetattr(f); t[2] &= ~termios.HUPCL; termios.tcsetattr(f, termios.TCSANOW, t)   # closing the port must not reset the chip
            fd, rest, asked = f, b'', 0; print('board connected', flush=True)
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
                    if len(w) == 6 and w[0] == b's' and all(x.isdigit() for x in w[1:]):
                        state.update(m=int(w[1]), p=int(w[2]), b=int(w[3]), a=int(w[4]), c=int(w[5])); seen = time.time()
        except (OSError, termios.error): pass
        with lock: fd = None
        os.close(f); seen = 0.0; print('board not connected', flush=True); time.sleep(1)

class H(BaseHTTPRequestHandler):
    protocol_version, timeout, disable_nagle_algorithm = 'HTTP/1.1', 15, True      # answers leave at once, for the games
    def out(self, code, body, kind='text/plain', cache='no-store'):
        self.send_response(code)
        for k, v in (('Content-Type', kind), ('Content-Length', str(len(body))), ('Cache-Control', cache), ('X-Content-Type-Options', 'nosniff')): self.send_header(k, v)
        if code >= 400: self.send_header('Connection', 'close')               # also ends a request whose body was not read
        self.end_headers(); self.wfile.write(body)
    def allowed(self):
        if self.headers.get('Host', '').lower() in HOSTS: return True
        self.out(403, b'wrong address'); return False
    def do_GET(self):
        if not self.allowed(): return
        p = urlsplit(self.path).path.rsplit('/', 1)[-1]                       # works under any path
        if p in FILES: name, kind, cache = FILES[p]; self.out(200, (here / name).read_bytes(), kind, cache)
        elif p == 'state': self.out(200, json.dumps({**state, 'ok': time.time() - seen < 4}).encode(), 'application/json')
        else: self.out(404, b'not here')
    def do_POST(self):
        if not self.allowed(): return
        if self.headers.get('Content-Length', '0') != '0' or 'Transfer-Encoding' in self.headers: return self.out(413, b'no body, please')
        u = urlsplit(self.path); page = u.path.rsplit('/', 1)[-1]; say = []
        for k, v in parse_qs(u.query[:200], keep_blank_values=True).items():
            c, v = ASK.get((page, k)), v[0]
            if not c or not (v.isascii() and v.isdigit() and len(v) < 8 and c[1] <= int(v) <= c[2]): return self.out(400, b'bad request')
            say.append(f'{c[0]} {int(v)}')
        if not say: return self.out(400, b'bad request')
        ok = all([send(x) for x in say]); self.out(200 if ok else 503, b'ok' if ok else b'board not connected')
    def handle(self):
        try: super().handle()
        except ConnectionError: pass                                          # the browser went away
    def log_message(self, *a): pass

threading.Thread(target=usb, daemon=True).start()
ThreadingHTTPServer((A.bind, A.port), H).serve_forever()
