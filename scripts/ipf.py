import numpy as np
def ipf(seed,tot,cons,iters=200,tol=1e-6):
    """seed: N x K nonneg; tot: N cell totals; cons: list of (idx array, k or list of k, target)."""
    X=seed.astype(float).copy()
    for it in range(iters):
        err=0
        for idx,k,t in cons:
            if isinstance(k,list): s=X[np.ix_(idx,k)].sum()
            else: s=X[idx,k].sum()
            if s<=0:
                continue
            f=t/s; err=max(err,abs(s-t)/max(t,1))
            if isinstance(k,list): X[np.ix_(idx,k)]*=f
            else: X[idx,k]*=f
        rs=X.sum(1);m=rs>0
        err=max(err,np.max(np.abs(rs[m]-tot[m])/np.maximum(tot[m],1)))
        X[m]*= (tot[m]/rs[m])[:,None]
        if err<tol: break
    return X,it,err
def integerize(X,tot,groups):
    """round per cell keeping cell totals, then fix group(unit) x k totals exactly by moving units within each group."""
    N,K=X.shape;F=np.floor(X).astype(int);R=X-F
    for i in range(N):
        need=int(tot[i])-F[i].sum()
        if need>0:
            o=np.argsort(-R[i])[:need];F[i,o]+=1
    for idx,targets in groups:  # targets: K-vector of ints summing to tot[idx].sum()
        cur=F[idx].sum(0);d=np.array(targets)-cur
        guard=0
        while np.any(d!=0) and guard<100000:
            guard+=1
            a=int(np.argmin(d));b=int(np.argmax(d))  # a surplus (d<0), b deficit
            if d[a]>=0 or d[b]<=0: break
            # cell in idx with F[,a]>0 maximizing X[,b]-F[,b]+ (F[,a]-X[,a])
            sc=(X[idx,b]-F[idx,b])+(F[idx,a]-X[idx,a]);sc[F[idx,a]<=0]=-1e9
            j=idx[int(np.argmax(sc))]
            if F[j,a]<=0: break
            F[j,a]-=1;F[j,b]+=1;d[a]+=1;d[b]-=1
    return F
