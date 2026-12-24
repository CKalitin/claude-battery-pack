"""Flex tap error for the 24 Dec busbars, new and swollen: should the busbar M3 taps move? Units mm.
Front end plate fixed (x XSF). Two models of where a bar sits when it is bolted down:
  hole = bars A, B, C follow the one stud in their round hole (cells 0, 2, 4), pack bars sit where the shunt and fuse block hold them (nominal x)
  mean = every bar follows the mean of the cells it joins
Swelling (2.85 mm over the stack, hard stop of the rods) moves every bar with the mean of its cells, in both models.
Error = tap position about T3 minus the flex hole's. Limits accepted 1 Dec: T2/T4 0.72, T1/T5 1.06. Hole play not counted."""
from itertools import permutations
I = .254; NOM = 36.35; PN = NOM + I; PF = 36.954
BARS = [(0, 1), (0, 1, 2, 3), (2, 3, 4, 5), (4, 5, 6, 7), (6, 7)]
STEP = (-3, -2, 0, 2, 3); LIM = (1.06, .72, None, .72, 1.06); GROW = 2.85
def ctr(c):                                   # centres, rear cell first, x = 0 at the inside of the front end plate
    x = -I; out = []
    for t in reversed(c): out.append(x - t / 2); x -= t + I
    return out[::-1]
mean = lambda v, b: sum(v[i] for i in b) / len(b)
N0 = ctr([NOM] * 8); NT = [mean(N0, b) for b in BARS]
def err(c, move, model, grow):
    x = ctr(c)
    if model == 'mean': T = [mean(x, b) for b in BARS]
    else: T = [NT[0], x[0] + 1.5 * PN, x[2] + 1.5 * PN, x[4] + 1.5 * PN, NT[4]]
    g = GROW * grow / 8; gx = [-(7 - i + .5) * g for i in range(8)]
    T = [T[i] + mean(gx, BARS[i]) + STEP[i] * (PF - PN) * move for i in range(5)]
    return [T[i] - T[2] - STEP[i] * PF for i in range(5)]
use = lambda e: max(abs(e[i]) / LIM[i] for i in (0, 1, 3, 4))
M = dict(C00=36.30, C01=36.35, C02=36.30, C03=36.40, C04=36.40, C05=36.55, C06=36.55, C07=36.55)
C = list(M.values()); best = [36.30, 36.55, 36.35, 36.55, 36.40, 36.55, 36.40, 36.30]
def worst(c, move, model, grow):              # worst of the two ways round
    es = [err(c, move, model, grow), err(c[::-1], move, model, grow)]
    return max(max(abs(e[1]), abs(e[3])) for e in es), max(max(abs(e[0]), abs(e[4])) for e in es), max(map(use, es))
if __name__ == '__main__':
    print('check, nominal cells, taps now, mean:', [round(v, 2) for v in err([NOM] * 8, 0, 'mean', 0)], 'hole:', [round(v, 2) for v in err([NOM] * 8, 0, 'hole', 0)])
    print('check, 36.70 cells, swelling only:', [round(v, 2) for v in err([36.70] * 8, 0, 'mean', 1)])
    for model in ('mean', 'hole'):
        print(f'\n== {model}: T2/T4 | T1/T5 | share of limit')
        for on, o in (('best', best), ('number', C)):
            for loss in (0, .1, .2):
                c = [t - loss for t in o]; row = []
                for mv in (0, .5, 1):
                    for gr in (0, 1): w = worst(c, mv, model, gr); row.append(f'{w[0]:.2f}|{w[1]:.2f}|{100*w[2]:3.0f}%')
                print(f'{on:6s} loss {loss:.1f}  now: {row[0]} new {row[1]} swollen   half: {row[2]} / {row[3]}   full: {row[4]} / {row[5]}')
        for mv in [k / 10 for k in range(11)]:
            print(f'  move {mv:.1f}: worst use, best order, loss 0-0.2, new+swollen: {100*max(worst([t-l for t in best],mv,model,g)[2] for l in (0,.1,.2) for g in (0,1)):.0f}%, number order {100*max(worst([t-l for t in C],mv,model,g)[2] for l in (0,.1,.2) for g in (0,1)):.0f}%')
