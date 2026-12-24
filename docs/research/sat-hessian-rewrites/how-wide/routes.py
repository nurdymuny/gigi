"""After seeing chains.csv: verify the explicit route family and first-interface cut."""
from capacity import cube, validate, out, table
import csv

def family(s):
    paths=[]
    cut=[]
    front=1<<(2*s)
    back=front*2
    for code in range(1<<(s-1)):
        x=1+2*code
        path=[x,x|front]
        x|=front
        cut.append(x)
        for i in range(1,s):
            if not x&(1<<i):
                x|=1<<(s+i-1)
                path.append(x)
                x|=1<<i
                path.append(x)
        path.append(x|back)
        paths.append(path)
    return dict(paths=paths,cut=cut)

if __name__=='__main__':
    rows=[]
    with (out/'supplement/chains.csv').open() as f:
        for rec in csv.DictReader(f):
            s=int(rec['s'])
            G,A,B,_=cube(s)
            cert=family(s)
            cap=validate(G,A,B,cert)
            assert cap==int(rec['capacity'])==1<<(s-1)
            rows.append(dict(s=s,disjoint_paths=cap,cut=len(cert['cut'])))
    table('supplement/routes',rows)
