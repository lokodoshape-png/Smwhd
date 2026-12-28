"""Bracos desenhados do ombro a mao: ombro -> cotovelo -> punho, com manga, luz de cima e contorno, na paleta do Ricky"""
import numpy as np
PELE=[(94,40,24),(176,92,52),(228,142,88),(252,184,128),(255,212,164)]; MANGA=[(12,12,16),(24,24,30),(36,37,45),(52,54,64)]; LIN=(44,18,16)
def cot(s,m,l1,l2,lado):
    """cotovelo por geometria: o braco nunca estica nem encolhe de forma impossivel"""
    s=np.array(s,float); m=np.array(m,float); v=m-s; d=np.hypot(*v); D=min(max(d,abs(l1-l2)+.5),l1+l2-.3); u=v/max(d,.01); a=(l1*l1-l2*l2+D*D)/(2*D); h=np.sqrt(max(0,l1*l1-a*a)); return s+u*a+np.array([-u[1],u[0]])*h*lado
def seg(shape,a,b,ra,rb):
    y,x=np.mgrid[0:shape[0],0:shape[1]].astype(float); a=np.array(a,float); b=np.array(b,float); v=b-a; L=max(v@v,.01); t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/L,0,1); px=a[0]+t*v[0]; py=a[1]+t*v[1]; dx,dy=x-px,y-py; r=ra+(rb-ra)*t; return np.hypot(dx,dy)/r,dx/r,dy/r
def pinta(T,q,dx,dy,cores,k):
    n=np.sqrt(np.clip(1-q*q,0,1)); luz=-.45*dx-.75*dy+.5*n; i=np.digitize(luz,[-.42,.0,.42,.82][:len(cores)-1]); C=np.array(cores,np.uint8)[i]; T[k,0:3]=C[k][:,::-1]; T[k,3]=255
def braco(T,s,m,l1=10.5,l2=11,lado=1,escuro=1.0,manga=True):
    c=cot(s,m,l1,l2,lado); sh=T.shape; A=np.zeros_like(T); ps=[tuple(int(v*escuro) for v in p) for p in PELE]
    qa=seg(sh,s,c,5.0,4.2); qb=seg(sh,c,m,4.3,3.6); pinta(A,*qa,ps,qa[0]<=1); pinta(A,*qb,ps,qb[0]<=1)
    if manga: fim=np.array(s)+(c-np.array(s))*.62; qm=seg(sh,s,fim,5.8,5.8); pinta(A,*qm,MANGA,qm[0]<=1)
    a=A[...,3]>0; v=np.pad(a,1); out=(v[:-2,1:-1]|v[2:,1:-1]|v[1:-1,:-2]|v[1:-1,2:])&~a; T[out]=(LIN[2],LIN[1],LIN[0],255); T[a]=A[a]
MAO=[".kkkkkk.","kssppppk","ksppppbk","kbkbkbbk","kppppppk","kpbpbpbk",".kkkkkk."]
def mao(T,m,escuro=1.0):
    cor={'k':LIN,'s':PELE[4],'p':PELE[3],'b':PELE[2]}; x0=int(round(m[0]))-4; y0=int(round(m[1]))-4
    for j,l in enumerate(MAO):
        for i,c in enumerate(l):
            if c!='.': r,g,b=(int(v*(escuro if c!='k' else 1)) for v in cor[c]); T[y0+j,x0+i]=(b,g,r,255)
