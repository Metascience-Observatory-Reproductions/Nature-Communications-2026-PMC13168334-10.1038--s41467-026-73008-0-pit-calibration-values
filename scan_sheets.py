"""Optional (needs openpyxl and sources/41467_2026_73008_MOESM4_ESM.xlsx): for every numeric column of every sheet,
test value = w*(k + u_i) at the printed precision, u = RandomState(seed).random_sample, seeds 0-100, w in a list of widths;
prints columns where >= half of the cells (and >= 10) match. Takes a few minutes."""
import openpyxl, numpy as np, sys
from pathlib import Path
wb=openpyxl.load_workbook(Path(__file__).resolve().parent/'sources'/'41467_2026_73008_MOESM4_ESM.xlsx',data_only=True)
seeds=range(0,101)
U={s:np.random.RandomState(s).random_sample(20000) for s in seeds}
widths=[1,0.5,0.25,0.2,0.1,0.05,0.025,0.02,0.01,0.005,0.001]
def dec(x):
    s=repr(float(x)); return len(s.split('.')[1]) if '.' in s and 'e' not in s else 0
hits=[]
for ws in wb.worksheets:
    cols={}
    for row in ws.iter_rows(values_only=True):
        for j,c in enumerate(row):
            cols.setdefault(j,[]).append(c)
    for j,c in cols.items():
        # numeric run after header
        vals=[x for x in c[1:] if isinstance(x,(int,float)) and not isinstance(x,bool)]
        if len(vals)<12 or len(vals)!=len([x for x in c[1:] if x is not None]): continue
        v=np.array(vals,float); tol=np.array([0.5*10**-dec(x) for x in vals])
        n=len(v)
        for s in seeds:
            u=U[s][:n]
            for w in widths:
                r=v/w-u; d=np.abs(r-np.round(r))*w
                m=(d<=tol*1.01)&(tol<w/20)
                if m.sum()>=max(10,0.5*n): hits.append((ws.title,j,s,w,int(m.sum()),n))
for h in hits: print(h)
print('done')
