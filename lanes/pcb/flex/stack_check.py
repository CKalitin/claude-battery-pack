"""Flex tap offsets for a given order of the 8 measured cells, relative to T3, against the 0.72 / 1.06 mm accepted before.\nTap models: A = cell boundary, B = mean of the cells each bar joins. Edit C when the clamped values arrive."""
from itertools import permutations
I=.254; P=36.954
def off(c):
    # cell centres, two tap models: cell boundary; mean of the cells each bar joins
    e=[0]
    for t in c: e.append(e[-1]+t+I)
    ctr=[e[i]+c[i]/2 for i in range(8)]
    bnd=[e[k]-I/2 for k in range(9)]
    A=[bnd[1],bnd[2],bnd[4],bnd[6],bnd[7]]
    m=lambda a,b:sum(ctr[a:b])/(b-a)
    B=[m(0,2),m(0,4),m(2,6),m(4,8),m(6,8)]
    out=[]
    for T in(A,B):
        out.append([round(T[i]-T[2]-d*P,2) for i,d in enumerate((-3,-2,0,2,3))])
    return out
C=[36.30,36.35,36.30,36.40,36.40,36.55,36.55,36.55]
print('sum',sum(C)); print('as numbered',off(C)); 
def score(c):
    o=off(c); return max(max(abs(x[1]),abs(x[3]))/.72,max(abs(x[0]),abs(x[4]))/1.06) for x in o)
S=sorted(set(permutations(C)),key=score)
print('best',S[0],off(S[0]),round(score(S[0]),2)); print('worst',S[-1],off(S[-1]),round(score(S[-1]),2)); print('as numbered score',round(score(tuple(C)),2))
print('8x36.35',off([36.35]*8)); print('8x36.34',off([36.3375]*8))
c=[t-.03 for t in C]; print('minus .03 each',off(c),round(score(c),2))
print('--- shrink per cell each order tolerates before 0.72/1.06')
for n,c in(('numbered',tuple(C)),('best',S[0]),('ends C00,C02 rest in order',(36.30,36.35,36.40,36.40,36.55,36.55,36.55,36.30)),('worst',S[-1])):
    d=-.2
    while score([t-d for t in c])<=1: d+=.005
    print(n,off(c)[0],'tolerates',round(d-.005,3))
print('T3 shift front fixed',146.8-sum(C[:4]),146.8-sum(C[4:]))
