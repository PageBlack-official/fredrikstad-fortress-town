# u langs en fasade fra pikselkolonne i et skråfoto: 1D-projektiv tilpasning u = (a x + b)/(c x + 1) på leste vinduer (minste kvadrater)
import sys, json, numpy as np
def fit(par):
    A=[];B=[]
    for x,u in par: A.append([x,1,-u*x]); B.append(u)
    return np.linalg.lstsq(np.array(A,float),np.array(B,float),rcond=None)[0]
def u(k,x): a,b,c=k; return (a*x+b)/(c*x+1)
if __name__=='__main__':
    J=json.load(open(sys.argv[1]))
    for nv,d in J.items():
        k=fit(d['ref']); res=[round(u(k,x)-uu,2) for x,uu in d['ref']]
        print(nv,'rest',res,'->',[round(u(k,x),2) for x in d['maal']])
