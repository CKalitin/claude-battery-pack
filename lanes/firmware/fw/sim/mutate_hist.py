"""Mutation check for core/pc_hist.c and core/pc_days.c: each change must make test_hist or test_days fail. python3 mutate_hist.py [text in the mutated code ...] (all: about 2 min)"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "..", "core")
M = {"pc_hist.c": [
    ("a >= 0 ? a + b / 2 : a - b / 2", "a"), ("v < -32767 ? -32767", "v < -32768 ? -32768"),
    ("if (!s->i_ok) { m->have = false; return; }", ""), ("m->level += (s->ma - m->level) / 64;", ""), ("(uint32_t)(s->ms - m->t_cand) >= PC_LVL_HOLD_MS", "1"),
    ("d != m->dir || (uint32_t)(s->ms - m->t_sw) >= PC_LVL_RAMP_MS", "true"), ("d != m->dir || ", ""), ("!m->moving && (uint32_t)(s->ms - m->t_sw) >= PC_LVL_CELL_MS", "true"),
    ("if (!a->nk || s->ma < a->min)", "if (s->ma < a->min)"), ("if (s->sw) a->sw++;", ""), ("if (s->c_ok && s->settled) {", "if (s->c_ok) {"), ("if (s->soc10 >= 0) {", "{"), ("if (s->cell_dc[k] != PC_HIST_NONE) { a->t", "{ a->t"),
    ("fold(&a->k[m], &a->k[m + 1]);", ""), ("while (p > 0 && mean(&a->k[p - 1]) > s->ma)", "while (0)"), ("if (q > best)", "if (best < 0)"), ("mean(&H) - mean(&L) < PC_LVL_BAND_MA", "0"),
    ("(int64_t)H.n * 10000", "(int64_t)L.n * 10000"), ("L.nc ? (int)pc_rdiv(L.c[g], L.nc) : -1; l->c_hi[g]", "H.nc ? (int)pc_rdiv(H.c[g], H.nc) : -1; l->c_hi[g]"),
    ("r->newest - slot < r->cap", "1"), ("k <= skip && k <= r->cap", "0"), ("if (h->sec.open && s->up_s < h->sec.slot) return;", ""), ("span_s <= 600 ? &h->sec : &h->min; uint8_t", "span_s < 600 ? &h->sec : &h->min; uint8_t"),
    ("up_now / r->period_s - late", "up_now / r->period_s"), ("r->open && r->slot + 1 == up_now", "r->open && r->slot + 1 <= up_now"), ("if (!io->emit(io->ctx, (const char *)b, PC_HDR)) return;", "io->emit(io->ctx, (const char *)b, PC_HDR);"), ("if (!io->emit(io->ctx, (const char *)b, bytes)) return;", "io->emit(io->ctx, (const char *)b, bytes);"),
    ("(unsigned long)p); if (!io->emit(io->ctx, b, (size_t)len)) return;", "(unsigned long)p); io->emit(io->ctx, b, (size_t)len);"), ("col[c]); if (!io->emit(io->ctx, b, (size_t)len)) return; }", "col[c]); io->emit(io->ctx, b, (size_t)len); }"), ("            if (!io->emit(io->ctx, b, (size_t)len)) return;\n", "            io->emit(io->ctx, b, (size_t)len);\n"),
    ("want < r->cap ? want : r->cap", "want"), ("end < m ? end : m", "m"), ("n[0] && n[1]", "true"), ("point(&h->min, (s0 + k) / 6, 1, io, o)", "point(r, (s0 + k) * m, m, io, o)")],
 "pc_days.c": [
    ("0xFFFFu ^ 1u", "0"), ("d > 0 || (d == 0 && a->up_s > b->up_s)", "a->boot > b->boot || (d == 0 && a->up_s > b->up_s)"), ("r->crc == crc_of(r)", "true"), ("if (!*any || after(&r, last))", "if (!*any)"),
    ("while (d->pos > 0 && blank(at(d, d->sec, d->pos - 1), REC)) d->pos--;", "d->pos = 0;"), ("r.crc != crc_of(&r) || ", ""), (" || (any && !after(&r, &last))", ""), ("q->check == q_check(q) && ", ""), ("last.boot + 1 : 1", "last.boot : 1"),
    ("if (!d->pos && !blank(d->log + off, PC_DAYS_SECTOR))", "if (0)"), ("if (d->pos >= PC_DAYS_PER_SEC) {", "if (d->pos > PC_DAYS_PER_SEC) {"), ("{ d->pos++; if (ok) q_set", "{ if (ok) d->pos++; if (ok) q_set"), ("if (ok) q_set(d->q, (d->q->head + 1)", "q_set(d->q, (d->q->head + 1)"),
    (": !memcmp(d->log + op->off, op->src, op->len))", ": true)"), ("else if (++d->fails >= 4) d->stopped = true;", ""), ("else if (++d->fails >= 4) d->stopped = true;", "else if (++d->fails >= 4) d->nsec = 0;"), ("++d->fails >= 4", "++d->fails >= 3"), ("if (ok) d->fails = 0; else", "if (!ok)"), ("|| d->stopped ||", "||"), ("ram_only = d->stopped || !d->nsec", "ram_only = !d->nsec"), ("ram_only = d->stopped || !d->nsec", "ram_only = d->stopped"),
    ("if (!io->emit(io->ctx, (const char *)h, PC_HDR)) return;", "io->emit(io->ctx, (const char *)h, PC_HDR);"), ("if (!io->emit(io->ctx, (const char *)&r, REC)) return;", "io->emit(io->ctx, (const char *)&r, REC);"), ("if (q->n == PC_DAYS_QUEUE) q_set", "if (0) q_set"), ("d->out -= d->out / UNIT * UNIT;", "d->out = 0;"), ("d->in -= d->in / UNIT * UNIT;", "d->in = 0;"),
    ("if (d->open && s->up_s < d->up_last) return;", ""), ("if (!s->i_ok && !s->c_ok) { d->have = false; return; }", ""), ("d->up_last = s->up_s;", ""), ("d->cov += dt;", ""), ("if (!s->i_ok || !s->c_ok) { d->have = false; return; }", ""), ("if (!s->i_ok || !s->c_ok) { d->have", "if (!s->i_ok || !s->c_ok) { d->cov += s->ms - d->t_ms; d->t_ms = s->ms; d->have"),
    (" && dt <= PC_DAYS_GAP_MS", ""), ("} else d->in += -uw * dt;", "} else d->out += -uw * dt;"), ("(uint32_t)(s->ms - d->pk_t) >= PC_DAYS_PEAK_MS", "1"), ("b < PC_DAYS_BINS ? b : PC_DAYS_BINS - 1", "0"), ("unix_s < PC_UNIX_MIN || ", ""), ("unix_s > PC_UNIX_MAX || ", ""),
    ("rd(d, c->sec, c->pos++, r) && (!c->any || after(r, &c->last))", "rd(d, c->sec, c->pos++, r)"), ("*r = *q_at(d->q, k); ok = !c->any || after(r, &c->last);", "*r = *q_at(d->q, k); ok = true;"), ("if (r->unix_s) u.unix0 =", "if (r->unix_s && !u.unix0) u.unix0 ="),
    ("(c->i + 1 < d->nsec || c->sec != d->sec || c->pos < d->pos)", "(c->sec != d->sec || c->pos < d->pos)"), (" || (c->i + 1 < d->nsec && c->sec == d->sec)", ""),
    ("&& !(nd.any && u.unix0 + u.end > nd.unix0 + nd.first + 60)", ""), ("if (!nd.unix0) nd.any = false;", ""), ("(nd.any && nd.boot == u.boot) || ", ""), ("< now) continue;", "< now) { }")]}
def one(a):
    name, x, y = a; src = open(os.path.join(C, name)).read()
    if src.count(x) != 1: return f"FOUND {src.count(x)}x: {x}"
    d = tempfile.mkdtemp(); os.makedirs(d + "/core"); os.makedirs(d + "/sim")
    for k in ("pc_hist.c", "pc_hist.h", "pc_days.c", "pc_days.h"): shutil.copy(os.path.join(C, k), d + "/core")
    for k in ("test_hist.c", "test_hist.py", "test_days.c"): shutil.copy(os.path.join(H, k), d + "/sim")
    open(os.path.join(d, "core", name), "w").write(src.replace(x, y)); r = None
    for t in ("hist", "days"):
        s = [f"{d}/sim/test_{t}.c", f"{d}/core/pc_hist.c"] + ([f"{d}/core/pc_days.c"] if t == "days" else [])
        if subprocess.run(["gcc", "-std=c99", "-w", "-O2", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-o", f"{d}/sim/test_{t}", *s, "-lm"]).returncode: r = f"NO BUILD: {x}"; break
    else:
        try: r = None if any(subprocess.run(c, capture_output=True, timeout=120).returncode for c in (["python3", d + "/sim/test_hist.py"], [d + "/sim/test_days"])) else f"SURVIVED {name}: {x}"
        except subprocess.TimeoutExpired: r = None
    shutil.rmtree(d); return r
J = [(k, a, b) for k, v in M.items() for a, b in v if len(sys.argv) < 2 or any(p in a for p in sys.argv[1:])]
if one(("pc_hist.c", "int64_t pc_rdiv(", "int64_t pc_rdiv(")) is None: sys.exit("the unchanged code fails")
with ThreadPoolExecutor(3) as p: bad = [r for r in p.map(one, J) if r]
for b in bad: print(b)
print(len(J), "mutants,", len(bad), "not killed"); sys.exit(bool(bad))
