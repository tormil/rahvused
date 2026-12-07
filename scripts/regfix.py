import numpy as np
def region_targets(regs,gridtot,shares,national):
    """regs: list of region keys; gridtot: dict r->total; shares: dict r->7-vector; national: 7-vector. returns integer dict r->7 vector with row sums=gridtot, col sums=national"""
    M=np.array([shares[r]/shares[r].sum()*gridtot[r] for r in regs],float)
    rt=np.array([gridtot[r] for r in regs],float)
    for _ in range(2000):
        M*= (national/M.sum(0))[None,:]
        M*= (rt/M.sum(1))[:,None]
    F=np.floor(M).astype(int);Rm=M-F
    # fix rows
    for i in range(len(regs)):
        need=int(rt[i])-F[i].sum()
        for j in np.argsort(-Rm[i])[:need]: F[i,j]+=1;Rm[i,j]-=1
    # fix columns by moving within rows (swap pairs)
    d=national.astype(int)-F.sum(0)
    while np.any(d!=0):
        a=int(np.argmin(d));b=int(np.argmax(d))  # col a surplus, col b deficit
        sc=Rm[:,b]-Rm[:,a];sc[F[:,a]<=0]=-1e9;i=int(np.argmax(sc))
        F[i,a]-=1;F[i,b]+=1;Rm[i,a]+=1;Rm[i,b]-=1;d[a]+=1;d[b]-=1
    return {r:F[i] for i,r in enumerate(regs)}
