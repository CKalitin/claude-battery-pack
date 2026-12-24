"""pmap(fn, items, n): fn over items in n forked copies of this process, results in item order. The model is shared by the fork, so nothing is rebuilt.
A child that dies or raises stops the run with FAIL: a missing result never reads as a pass. PAR_JOBS=1 runs in one process (comparison runs)."""
import os, pickle, select, signal, struct, sys, time, traceback
JOBS = max(1, int(os.environ.get("PAR_JOBS", "3")))
LIMIT = float(os.environ.get("PAR_LIMIT", "1500"))                       # s; a stuck worker is a FAIL, not an endless run
def _serial_occ():
    """In a forked child OCC's thread pool has no threads left, so a parallel boolean waits forever (seen 24 Dec): booleans run single-threaded there."""
    import OCP.BRepAlgoAPI as A
    for n in dir(A):
        c = getattr(A, n)
        if hasattr(c, "SetRunParallel"): c.SetRunParallel = lambda self, flag: None
def pmap(fn, items, n=None):
    items = list(items); n = min(n or JOBS, len(items))
    if n <= 1: return [fn(x) for x in items]
    sys.stdout.flush(); sys.stderr.flush(); kids = []
    for i in range(1, n):
        r, w = os.pipe(); pid = os.fork()
        if pid == 0:
            os.close(r)
            try:
                _serial_occ(); data = pickle.dumps(("ok", [fn(x) for x in items[i::n]]))
            except BaseException: data = pickle.dumps(("err", traceback.format_exc()))
            with os.fdopen(w, "wb") as f: f.write(struct.pack("<q", len(data)) + data)
            os._exit(0)
        os.close(w); kids.append((i, pid, r))
    out = [None] * len(items); out[0::n] = [fn(x) for x in items[0::n]]
    for i, pid, r in kids:
        raw, end = b"", time.time() + LIMIT
        while True:
            if not select.select([r], [], [], max(0.0, end - time.time()))[0]:
                for _, q, _ in kids:
                    try: os.kill(q, signal.SIGKILL)
                    except ProcessLookupError: pass
                raise SystemExit(f"FAIL: check worker gave no result in {LIMIT:.0f} s")
            c = os.read(r, 1 << 20)
            if not c: break
            raw += c
        os.close(r)
        _, st = os.waitpid(pid, 0)
        if st or len(raw) < 8 or len(raw) - 8 != struct.unpack("<q", raw[:8])[0]: raise SystemExit(f"FAIL: check worker died (status {st}), no result")
        k, v = pickle.loads(raw[8:])
        if k != "ok": raise SystemExit("FAIL: check worker raised\n" + v)
        out[i::n] = v
    return out
