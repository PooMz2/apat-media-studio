"""Apply company branding to a character picture: helmet colour by level and the real logo.
usage: brand_char.py <in.png> <out.png> <level colour> <helmet y max> <hat text box x0,y0,x1,y1> <chest text box x0,y0,x1,y1>"""
import io, sys, numpy as np, cairosvg
from PIL import Image
from scipy import ndimage as ndi
# helmet colours from company notice 028/2566 (hue 0-255, saturation scale, value scale)
HAT={'yellow':(36,1.0,1.04),'blue':(156,1.0,0.72),'green':(88,0.95,0.80),'sky':(140,0.62,1.0),'grey':(150,0.10,0.78),'gold':(30,0.80,0.84),'white':(150,0.04,1.10)}
def fill(a, box, sel):
    x0,y0,x1,y1=box; reg=a[y0:y1,x0:x1,:3]; m=sel(reg.astype(int)); m=ndi.binary_dilation(m,iterations=3)
    idx=ndi.distance_transform_edt(m,return_distances=False,return_indices=True); reg[:]=reg[idx[0],idx[1]]
    a[y0:y1,x0:x1,:3]=ndi.gaussian_filter(reg.astype(float),(2,2,0))*m[...,None]+reg*(~m[...,None])
def run(src,out,colour,ymax,hat,chest):
    im=Image.open(src).convert('RGBA'); a=np.array(im)
    fill(a,hat,lambda r:r.max(axis=2)<110); fill(a,chest,lambda r:r.min(axis=2)>200)
    hsv=np.array(Image.fromarray(a[...,:3]).convert('HSV')).astype(float); h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
    hel=(h>10)&(h<40)&(s>90)&(v>140)&(np.arange(a.shape[0])[:,None]<ymax)
    th,ks,kv=HAT[colour]; h[hel]=th+(h[hel]-25)*0.5; s[hel]=np.clip(s[hel]*ks,0,255); v[hel]=np.clip(v[hel]*kv,0,255)
    a[...,:3]=np.array(Image.fromarray(hsv.astype(np.uint8),'HSV').convert('RGB')); im=Image.fromarray(a,'RGBA')
    R=lambda n,w,h:Image.open(io.BytesIO(cairosvg.svg2png(url='assets/brand/'+n,output_width=w,output_height=h)))
    hw=hat[2]-hat[0]; hh=int(hw/4.54); lg=R('apat_logo.svg',hw,hh)
    plate=Image.new('RGBA',(hw+12,hh+10),(255,255,255,235)); im.paste(plate,(hat[0]-6,(hat[1]+hat[3]-hh)//2-5),plate); im.alpha_composite(lg,(hat[0],(hat[1]+hat[3]-hh)//2))
    cw=int((chest[2]-chest[0])*1.45); ch=int(cw/4.54); im.alpha_composite(R('apat_logo_white.svg',cw,ch),(chest[0],(chest[1]+chest[3]-ch)//2))
    im.save(out); print(out,colour)
if __name__=='__main__':
    b=lambda s:tuple(int(x) for x in s.split(','))
    run(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),b(sys.argv[5]),b(sys.argv[6]))
