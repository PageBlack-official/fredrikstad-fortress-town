# hom.py L H "LBx,LBy;LTx,LTy;RTx,RTy;RBx,RBy" [x,y ...]: bilde -> (u,z) på veggen (L lang, takfot H)
import sys,numpy as np
L=float(sys.argv[1]); H=float(sys.argv[2])
P=[tuple(map(float,p.split(','))) for p in sys.argv[3].split(';')]
Q=[(0,0),(0,H),(L,H),(L,0)]
A=[]
for (x,y),(u,z) in zip(P,Q):
    A.append([x,y,1,0,0,0,-u*x,-u*y,-u]); A.append([0,0,0,x,y,1,-z*x,-z*y,-z])
M=np.linalg.svd(np.array(A))[2][-1].reshape(3,3)
def f(x,y):
    v=M@[x,y,1]; return v[0]/v[2],v[1]/v[2]
for a in sys.argv[4:]:
    if ':' in a:   # boks navn:x0,y0,x1,y1
        n,b=a.split(':'); x0,y0,x1,y1=map(float,b.split(','))
        u0,z0=f(x0,y1); u1,z1=f(x1,y0); u0b,_=f(x0,y0); u1b,_=f(x1,y1)
        ua=(u0+u0b)/2; ub=(u1+u1b)/2
        print(f"{n}: u {ua:.2f} b {ub-ua:.2f} z {z0:.2f} h {z1-z0:.2f}")
    else:
        x,y=map(float,a.split(',')); print(a, 'u %.2f z %.2f'%f(x,y))
