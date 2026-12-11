# Own renderer: smooth stepped knob + raised pointer bar; optional brushed-metal coloured cap.
# Light fixed in panel space (approved top light), only knob parts rotate.
import numpy as np, math
from PIL import Image
from scipy import ndimage as ndi
S=3; W=400; N=W*S; C=N/2
yy,xx=np.mgrid[0:N,0:N].astype(float); X=xx-C+.5; Y=yy-C+.5
R=np.hypot(X,Y)
rng=np.random.default_rng(11)
STREAK=ndi.gaussian_filter1d(rng.standard_normal(4096),1.5)  # angular streak table for brushed metal
def sm(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def render(style, angle_deg, cap_rgb=(53,53,56), ptr_rgb=(240,240,240), size=W):
    a=math.radians(angle_deg); ca,sa=math.cos(a),math.sin(a)
    kx=X*ca+Y*sa; ky=-X*sa+Y*ca; th=np.arctan2(kx,-ky)
    big = style=='big'
    RS=(168 if big else 150)*S                 # skirt radius
    RC=(128 if big else 96)*S                  # cap radius
    # heights: skirt plateau, step up to cap, rounded edges
    h=np.zeros_like(R)
    e1=sm((RS-R)/(10*S)); h+=e1*26*S
    e2=sm((RC-R)/(8*S));  h+=e2*(20 if big else 30)*S
    h+=np.where(R<RC, 3*S*(1-(R/RC)**2),0)     # slight dome
    # pointer bar (raised) on the cap
    pw=(9 if big else 11)*S; py0=-(RC-10*S); py1=-(RC*(0.30 if big else 0.15))
    dy=np.clip(ky,py0,py1)-ky; dist=np.hypot(kx,dy)
    bar=sm((pw-dist)/(2*S))*(R<RC-4*S)
    h+=bar*(3 if big else 9)*S
    h=ndi.gaussian_filter(h,.8*S)
    gy,gx=np.gradient(h); nx,ny=-gx,-gy; nl=np.sqrt(nx*nx+ny*ny+1); nx,ny,nz=nx/nl,ny/nl,1/nl
    L=np.array([0,-.5,.866]); L/=np.linalg.norm(L); H=L+np.array([0,0,1.]); H/=np.linalg.norm(H)
    ndl=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1); ndh=np.clip(nx*H[0]+ny*H[1]+nz*H[2],0,1)
    on_cap=R<RC; black=np.array([.045,.045,.05])
    alb=np.where(on_cap[...,None], np.array(cap_rgb)/255, black)
    alb=alb*(1-bar[...,None])+np.array(ptr_rgb)[None,None,:]/255*bar[...,None]
    kd=np.where(on_cap,.6,.55); ks=np.where(on_cap,.25,.30); shn=np.where(on_cap,30.,60.)
    spec=ks*ndh**shn
    if big:   # brushed metal: angular streaks (rotate with knob) + fixed conical sheen (light-fixed)
        idx=((th+math.pi)/(2*math.pi)*4095).astype(int)
        streak=STREAK[idx]*0.06
        phi=np.arctan2(X,-Y)               # panel-space angle, light from top
        cone=0.18*np.cos(2*phi)**2*on_cap*(1-bar)
        alb=alb*(1+streak[...,None]*on_cap[...,None]*(1-bar[...,None]))
        spec=spec+cone*(R/RC)
    amb=.30+.10*nz
    blur=ndi.gaussian_filter(h,10*S); ao=np.clip(1-.02*np.clip(blur-h,0,None)/S*3,.55,1)
    lit=np.clip(alb*(amb+kd*ndl)[...,None]*ao[...,None]+spec[...,None]*.9*ao[...,None],0,1)
    cov=sm((RS-R)/(1.2*S)+.5)
    shadow=ndi.gaussian_filter((np.hypot(X,Y-9*S)<RS).astype(float),9*S)*.55
    A=1-(1-shadow)*(1-cov)
    c=np.where(A[...,None]>1e-6,lit*cov[...,None]/np.maximum(A[...,None],1e-6),0)
    img=np.dstack([np.clip(c,0,1),A])
    return Image.fromarray((img*255+.5).astype(np.uint8),'RGBA').resize((size,size),Image.LANCZOS)
