import cv2, numpy as np, json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
g=cv2.imread('areaG6.png'); ai=cv2.imread('areaD8_ai.jpg'); OH,OW=ai.shape[:2]; GH,GW=g.shape[:2]; NEXT=0; OH0=OH-NEXT
# ---- homography guide->AI (as in border_check2)
def wg(im):
    b,gg,r=[im[...,i].astype(int) for i in range(3)]; return ((b>r+18)&(b>150)).astype(np.float32)
def wa(im):
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); h=hsv[...,0].astype(int)*2; s=hsv[...,1]; return ((h>165)&(h<235)&(s>90)).astype(np.float32)
a0=cv2.resize(ai,(GW,GH),interpolation=cv2.INTER_AREA)
sc=0.5; A=cv2.resize(cv2.GaussianBlur(wg(g),(0,0),6),None,fx=sc,fy=sc); B=cv2.resize(cv2.GaussianBlur(wa(a0),(0,0),6),None,fx=sc,fy=sc)
M=np.load('M_align4.npy').astype(np.float64)
if M.shape[0]==2: M=np.vstack([M,[0,0,1]])
S=np.diag([sc,sc,1.0]); Mf=np.linalg.inv(S)@M.astype(np.float64)@S
K=np.diag([OW/GW,OH0/GH,1.0]); Mai=np.array([[1,0,0],[0,1,NEXT],[0,0,1.0]])@K@Mf   # guide px -> AI px
Mai0=Mai.copy()
def _wa(im):
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); h_=hsv[...,0].astype(int)*2; s_=hsv[...,1]; v_=hsv[...,2]
    return (((h_>150)&(h_<240)&(s_>70))|((h_>150)&(h_<235)&(v_<120))).astype(np.float32)
_MG=cv2.warpPerspective(wg(g),Mai0,(OW,OH),flags=cv2.INTER_LINEAR); _MA=_wa(ai)
_ga=cv2.GaussianBlur(_MG,(0,0),5); _gb=cv2.GaussianBlur(_MA,(0,0),5)
_fl=cv2.calcOpticalFlowFarneback((_ga*255).astype(np.uint8),(_gb*255).astype(np.uint8),None,0.5,5,41,5,7,1.5,0)
_edge=np.maximum(cv2.morphologyEx((_MG>0.5).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8)),cv2.morphologyEx((_MA>0.5).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8)))
_dist=cv2.distanceTransform((_edge==0).astype(np.uint8),cv2.DIST_L2,5); _wt=np.exp(-_dist/120.0)
_wt=_wt*(np.hypot(_fl[...,0],_fl[...,1])<60)
FLX=cv2.GaussianBlur(_fl[...,0]*_wt,(0,0),12); FLY=cv2.GaussianBlur(_fl[...,1]*_wt,(0,0),12)
FLX[:]=0; FLY[:]=0
def _flowadd(Q):
    xs=np.clip(Q[:,0].round().astype(int),0,OW-1); ys=np.clip(Q[:,1].round().astype(int),0,OH-1)
    return Q+np.stack([FLX[ys,xs],FLY[ys,xs]],1)
px=json.load(open('all_px.json'))['pts']; groups=json.load(open('all_groups.json'))
_mp=json.load(open('man_px.json'))['pts']; _mc=json.load(open('man_counts.json'))
def _toai(p): 
    q=cv2.perspectiveTransform(np.array([[[p[0],p[1]]]],np.float64),Mai)[0]; q=_flowadd(q)[0]; return (int(round(q[0])),int(round(q[1])))
KIN_PATH=[_toai(p) for p in _mp[:_mc['kp']]]
KIN_POLY=[_toai(p) for p in _mp[_mc['kp']:_mc['kp']+_mc['kq']]]
LAB_BS,LAB_AZ=[_toai(p) for p in _mp[_mc['kp']+_mc['kq']:]]
def tr(idx):
    P=np.array([[px[i][0],px[i][1]] for i in range(*idx)],np.float64)
    far=(P[:,0]<-500)|(P[:,0]>GW+500)|(P[:,1]<-500)|(P[:,1]>GH+500)
    Q=cv2.perspectiveTransform(np.clip(P,-500,GW+500)[None] if False else P[None],Mai)[0]; Q=_flowadd(Q); Q[far]=-99999; return Q
def raster(kind,only_outer=True):
    m=np.zeros((GH,GW),np.uint8)
    for kd,a_,b_,hole in groups:
        if kd!=kind: continue
        P=np.array([[px[i][0],px[i][1]] for i in range(a_,b_)],np.float64)
        cv2.fillPoly(m,[np.clip(P,-30000,30000).astype(np.int32)],0 if hole else 255)
    w=cv2.warpPerspective(m,Mai,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    xs,ys=np.meshgrid(np.arange(OW,dtype=np.float32),np.arange(OH,dtype=np.float32))
    return cv2.remap(w,xs-FLX.astype(np.float32),ys-FLY.astype(np.float32),cv2.INTER_LINEAR)
mc=raster('control'); mh0=raster('hostile'); mcr=raster('crimea'); mu=raster('ukr'); mn=raster('neigh')
_hs=cv2.cvtColor(ai,cv2.COLOR_BGR2HSV); _h=_hs[...,0].astype(int)*2; _s=_hs[...,1]; _v=_hs[...,2]
_w=(((_h>165)&(_h<235)&(_s>90))|((_h>150)&(_h<200)&(_s>80)&(_v<200))).astype(np.uint8); _w=cv2.dilate(cv2.morphologyEx(_w,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),np.ones((9,9),np.uint8))
known=np.maximum(np.maximum(mu,mn),np.maximum(mc,mcr)); known=cv2.dilate(known,np.ones((7,7),np.uint8))
mh=mh0
print('occupied cover',(mc>0).mean(),'hostile',(mh>0).mean(),'crimea',(mcr>0).mean())
# water mask in AI image
hsv=cv2.cvtColor(ai,cv2.COLOR_BGR2HSV); h=hsv[...,0].astype(int)*2; s=hsv[...,1]; v=hsv[...,2]
water=(((h>165)&(h<235)&(s>90))|((h>150)&(h<200)&(s>80)&(v<200))).astype(np.uint8)
water=cv2.morphologyEx(water,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); WM=cv2.GaussianBlur(cv2.dilate(water,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),2)
occ=np.maximum(np.maximum(mc,mh),mcr).astype(np.float32)/255
occ=cv2.GaussianBlur(occ,(0,0),4)
_kp=np.zeros((OH,OW),np.float32)
cv2.fillPoly(_kp,[np.array(KIN_POLY,np.int32)],1.0)
occ=np.maximum(occ,cv2.GaussianBlur(_kp,(0,0),2.5))
land=1-np.clip(WM,0,1)
mm=(occ*land)[...,None]
aif=ai.astype(np.float32)/255
gray=aif.mean(2,keepdims=True); ash=np.concatenate([gray*0.62+0.08,gray*0.62+0.08,gray*0.66+0.09],2)
out=aif*(1-0.85*mm)+ash*0.85*mm
# ---- front line from the vector data: boundary of occupied polygons, minus coast, Russian border, Crimea
dw=cv2.distanceTransform((water==0).astype(np.uint8),cv2.DIST_L2,5)
mhe=cv2.morphologyEx((mh>0).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); dr=cv2.distanceTransform((mhe==0).astype(np.uint8),cv2.DIST_L2,5)
cre=cv2.morphologyEx((mcr>0).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); dc=cv2.distanceTransform((cre==0).astype(np.uint8),cv2.DIST_L2,5)
edge=np.zeros((OH,OW),np.uint8); kept=0; FEND=[]
inuk=cv2.dilate(mu,np.ones((41,41),np.uint8))>0
mfl=np.maximum(mc,mcr); mfl=cv2.morphologyEx(mfl,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
mfl=(cv2.GaussianBlur(mfl.astype(np.float32)/255,(0,0),3.0)>0.5).astype(np.uint8)
cnts,_=cv2.findContours(mfl,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
for c in cnts:
    pts=c[:,0,:]; n=len(pts); run=[]; last=[None]
    def flush():
        global run,kept
        if len(run)>1 and sum(math.hypot(run[k+1][0]-run[k][0],run[k+1][1]-run[k][1]) for k in range(len(run)-1))>40:
            if last[0] is not None and math.hypot(last[0][0]-run[0][0],last[0][1]-run[0][1])<90: run=[last[0]]+run
            r=np.array(run,np.float32).reshape(-1,1,2); r=cv2.approxPolyDP(r,1.2,False); last[0]=run[-1]
            cv2.polylines(edge,[r.astype(np.int32)],False,255,2,cv2.LINE_AA); FEND.append((int(r[0,0,0]),int(r[0,0,1]))); FEND.append((int(r[-1,0,0]),int(r[-1,0,1]))); kept+=len(run)
        run=[]
    for k in range(n):
        x,y=int(pts[k][0]),int(pts[k][1])
        kin=False
        ok=(dw[y,x]>4) and not (1560<=x<=1850 and 1050<=y<=1230) and not (x<1424 and 1098<=y<=1150) and dr[y,x]>24 and (dc[y,x]>(0 if kin else 14)) and inuk[y,x]
        if ok: run.append((x,y))
        else: flush()
    flush()
cv2.polylines(edge,[np.array([(1424,1105)]+list(KIN_PATH),np.int32).reshape(-1,1,2)],False,255,2,cv2.LINE_AA)  # Kinburn extension (joined to main line)
print('front line pts',kept)
bd=np.zeros((OH,OW),np.uint8)
for kd,a_,b_,hole in groups:
    if kd!='ukr': continue
    Q=tr((a_,b_)); n=len(Q); run=[]; lastb=[None]
    def fl2():
        global run
        if len(run)>1 and sum(math.hypot(run[k+1][0]-run[k][0],run[k+1][1]-run[k][1]) for k in range(len(run)-1))>40:
            if lastb[0] is not None and math.hypot(lastb[0][0]-run[0][0],lastb[0][1]-run[0][1])<220: run=[lastb[0]]+run
            lastb[0]=run[-1]
            cv2.polylines(bd,[np.array(run,np.int32).reshape(-1,1,2)],False,255,2,cv2.LINE_AA)
        elif len(run)>1 and lastb[0] is not None and math.hypot(lastb[0][0]-run[0][0],lastb[0][1]-run[0][1])<220:
            rr=[lastb[0]]+run; lastb[0]=rr[-1]
            cv2.polylines(bd,[np.array(rr,np.int32).reshape(-1,1,2)],False,255,2,cv2.LINE_AA)
        run=[]
    for k in range(n):
        x,y=int(Q[k][0]),int(Q[k][1])
        if 0<=x<OW and 0<=y<OH and dr[y,x]<=26 and dw[y,x]>9 and dc[y,x]>70 and not (950<=x<=1120 and 1200<=y<=1420): run.append((x,y))
        else: fl2()
    fl2()
cv2.line(bd,(1315,113),(1345,116),255,2,cv2.LINE_AA)  # close small gap in the northern border
_bp=np.argwhere(bd>0)
for (ex_,ey_) in FEND:
    if len(_bp)==0: break
    dd=np.hypot(_bp[:,1]-ex_,_bp[:,0]-ey_); i_=dd.argmin()
    if 3<dd[i_]<110: cv2.line(edge,(ex_,ey_),(int(_bp[i_,1]),int(_bp[i_,0])),255,2,cv2.LINE_AA)
bd=bd.astype(np.float32)/255
b1=cv2.GaussianBlur(bd,(0,0),2.0); b2=cv2.GaussianBlur(bd,(0,0),7)
al=np.clip(bd*0.95+b1*0.5+b2*0.25,0,1)[...,None]
crim_bgr=np.array([0.17,0.17,0.88],np.float32)   # deep red, BGR
out=out*(1-al)+crim_bgr*al
edge=edge.astype(np.float32)/255
g1=cv2.GaussianBlur(edge,(0,0),3); g2=cv2.GaussianBlur(edge,(0,0),10)
og=np.stack([g2*0.2+g1*0.3+edge*0.45,g2*0.5+g1*0.65+edge*0.8,g2*1.0+g1*1.0+edge*1.0],-1)
out=1-(1-out)*(1-np.clip(og*1.8,0,1))
canvas=(np.clip(out,0,1)*255).astype(np.uint8)
pil=Image.fromarray(cv2.cvtColor(canvas,cv2.COLOR_BGR2RGB)).convert('RGBA'); lay=Image.new('RGBA',(OW,OH),(0,0,0,0)); d=ImageDraw.Draw(lay)
# dotted border Ukraine/friendly neighbours
def dotted(pts,gap=17,dot=2.8):
    for a_,b_ in zip(pts[:-1],pts[1:]):
        L=math.hypot(b_[0]-a_[0],b_[1]-a_[1]); n=int(L//gap)
        for kk in range(n+1):
            x=a_[0]+(b_[0]-a_[0])*kk*gap/max(L,1e-6); y=a_[1]+(b_[1]-a_[1])*kk*gap/max(L,1e-6)
            d.ellipse([x-dot,y-dot,x+dot,y+dot],fill=(255,255,255,205))
for kd,a,b_,hole in groups:
    if kd!='line': continue
    Q=tr((a,b_)); seg=[]
    for p in Q:
        if -60<p[0]<OW+60 and -60<p[1]<OH+60: seg.append((float(p[0]),float(p[1])))
        else:
            if len(seg)>1: dotted(seg)
            seg=[]
    if len(seg)>1: dotted(seg)
BASK='/System/Library/Fonts/Supplemental/Baskerville.ttc'
def text(txt,xy,size,spacing=0,italic=False,alpha=215):
    f=ImageFont.truetype(BASK,size,index=(5 if italic else 4))
    tw=sum(d.textlength(c,font=f)+spacing for c in txt)-spacing; x0=xy[0]-tw/2; y=xy[1]-size*0.6
    gl=Image.new('RGBA',lay.size,(0,0,0,0)); gd=ImageDraw.Draw(gl); xx=x0
    for c in txt: gd.text((xx,y),c,font=f,fill=(255,196,105,int(alpha*0.9))); xx+=gd.textlength(c,font=f)+spacing
    lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(max(4,size*0.16))))
    dk=Image.new('RGBA',lay.size,(0,0,0,0)); dd=ImageDraw.Draw(dk); xx=x0
    for c in txt: dd.text((xx,y),c,font=f,fill=(10,5,0,120),stroke_width=max(3,size//10)); xx+=dd.textlength(c,font=f)+spacing
    lay.alpha_composite(dk.filter(ImageFilter.GaussianBlur(max(3,size*0.12))))
    xx=x0
    for c in txt: d.text((xx+2,y+2),c,font=f,fill=(35,18,0,int(alpha*0.65))); xx+=d.textlength(c,font=f)+spacing
    xx=x0
    for c in txt: d.text((xx,y),c,font=f,fill=(255,246,222,255),stroke_width=2,stroke_fill=(30,16,2,200)); xx+=d.textlength(c,font=f)+spacing
# label positions via projecting lon/lat -> guide px: reuse dump of labels
lab=json.load(open('lab_px.json'))['pts']
names=json.load(open('lab_names.json'))
for (t,sz,sp,it),p in zip(names,lab):
    q=cv2.perspectiveTransform(np.array([[[p[0],p[1]]]],np.float64),Mai)[0][0]
    OVR={'B L A C K   S E A':LAB_BS,'SEA OF AZOV':(1845,1215),'C R I M E A':(1600,1314),'U K R A I N E':(1085,615),'R O M A N I A':(560,1255),'M O L D O V A':(770,990)}
    if t in OVR: q=(OVR[t][0],OVR[t][1])

    if t: text(t,(float(q[0]),float(q[1])),int(sz*OW/1920),sp,it)
res=Image.alpha_composite(pil,lay).convert('RGB')
arr=np.asarray(res).astype(np.float32)/255; yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32); vg=1-0.2*np.clip((np.hypot((xx-OW/2)/(OW/2),(yy-OH/2)/(OH/2))-0.7),0,1)
res=Image.fromarray((np.clip(arr*vg[...,None],0,1)*255).astype(np.uint8)); res.save(os.environ.get('OUTNAME','area_still.png')); print('saved',res.size)
