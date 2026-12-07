import sys,hashlib,numpy as np
from pathlib import Path; S=str(Path(__file__).resolve().parents[2]/"scripts")
for f,h in {"ricci_su3_test2_family.py":"2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305","ricci_su2_spin_sector.py":"9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50"}.items():
    assert hashlib.sha256(open(f"{S}/{f}","rb").read()).hexdigest()==h, f
sys.path.insert(0,S); import ricci_su3_test2_family as src
SPIN,C,F=src.su2_data()
print("C[0,1,:]=",C[0,1],"F[0,1,:]=",F[0,1])
def bM(M,t):  # my theta-coefficient matrix -> builder orthonormal rows
    g=np.array([t,1,1.]); return [2*M[i]/np.sqrt(g[i]) for i in range(3)]
for t in (1.0,2.5):
    g=[t,1,1]
    print(f"t={t} energy theta={src.energy(C,g,F,bM(np.zeros((3,3)),t)):.2e} alpha={src.energy(C,g,F,bM(np.eye(3),t)):.2e}")
    H,G=src.hessian_and_gauge(C,g,F,bM(np.zeros((3,3)),t),SPIN.spin_rep(0))
    print("  theta j=0 sqrt(eig H):",np.round(np.sqrt(np.abs(np.linalg.eigvalsh(H))),6), " expect 2sqrt t=",2*np.sqrt(t)," 2/sqrt t=",2/np.sqrt(t))
    H,G=src.hessian_and_gauge(C,g,F,bM(np.eye(3),t),SPIN.spin_rep(0))
    print("  alpha j=0 sqrt|eig H|:",np.round(np.sqrt(np.abs(np.linalg.eigvalsh(H))),6))
    print("  paper six at alpha:",sorted([np.sqrt(t+8)-np.sqrt(t),np.sqrt(t+8)+np.sqrt(t)]+[2*np.sqrt(t)+2/np.sqrt(t)]*2+[4/np.sqrt(t)]*2))
    for j in (12,):
        H,G=src.hessian_and_gauge(C,g,F,bM(np.eye(3),t),SPIN.spin_rep(j)); A=H+G@G.conj().T
        e=np.linalg.eigvalsh(0.5*(A+A.conj().T)); h=np.linalg.eigvalsh(H)
        print(f"  alpha j={j}: min sqrt eig(H+GG*)={np.sqrt(e[0]):.6f}  paper j=10 exterior sqrt(t+120)-sqrt t={np.sqrt(t+120)-np.sqrt(t):.6f}, 12/sqrt t={12/np.sqrt(t):.6f}")
