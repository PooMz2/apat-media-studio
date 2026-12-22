"""Trace assets/brand/apat_logo.jpg into SVG files and verify them against the source image."""
import io, numpy as np, potrace, cairosvg
from PIL import Image
SRC='assets/brand/apat_logo.jpg'; B='#01ADEF'; K='#231F20'
im=Image.open(SRC).convert('RGB'); W,H=im.size
a=np.array(im.resize((W*2,H*2),Image.LANCZOS)).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]
blue=(b-r>70)&(b>150); black=np.maximum(np.maximum(r,g),b)<128
def path(mask):
    out=[]
    for c in potrace.Bitmap(~mask).trace(turdsize=20,alphamax=1.0,opticurve=True,opttolerance=0.4):
        p=c.start_point; s=[f'M{p.x/2:.2f},{p.y/2:.2f}']
        for seg in c.segments:
            if seg.is_corner: s.append(f'L{seg.c.x/2:.2f},{seg.c.y/2:.2f}L{seg.end_point.x/2:.2f},{seg.end_point.y/2:.2f}')
            else: s.append(f'C{seg.c1.x/2:.2f},{seg.c1.y/2:.2f} {seg.c2.x/2:.2f},{seg.c2.y/2:.2f} {seg.end_point.x/2:.2f},{seg.end_point.y/2:.2f}')
        out.append(''.join(s)+'Z')
    return ''.join(out)
def svg(vb,body,t): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{t}"><title>{t}</title>{body}</svg>\n'
pb,pk=path(blue),path(black); mk=blue.copy(); mk[:,1200:]=False; pm=path(mk)
files={'apat_logo.svg':svg(f'0 0 {W} {H}',f'<path fill="{B}" fill-rule="evenodd" d="{pb}"/><path fill="{K}" fill-rule="evenodd" d="{pk}"/>','Asia Precision A.T.'),
 'apat_logo_white.svg':svg(f'0 0 {W} {H}',f'<path fill="{B}" fill-rule="evenodd" d="{pb}"/><path fill="#FFFFFF" fill-rule="evenodd" d="{pk}"/>','Asia Precision A.T.'),
 'apat_mark.svg':svg(f'0 0 {H} {H}',f'<path fill="{B}" fill-rule="evenodd" d="{pm}"/>','Asia Precision A.T. mark')}
for n,s in files.items():
    for d in ('assets/brand','video/public/assets/brand'): open(f'{d}/{n}','w').write(s)
    print(n,len(s)//1024,'KB')
R=lambda n,w,h,bg: Image.open(io.BytesIO(cairosvg.svg2png(url='assets/brand/'+n,output_width=w,output_height=h,background_color=bg))).convert('RGB')
x=np.array(R('apat_logo.svg',W,H,'white')).astype(int); d=np.abs(np.array(im).astype(int)-x).max(axis=2)
print('pixels differing >60:',round((d>60).mean()*100,3),'%  mean diff',round(d.mean(),2))
S='/tmp/claude-1000/s/179226449277/scratchpad/'
st=Image.new('RGB',(1280,880),'white'); st.paste(im.resize((1280,282)),(0,0)); st.paste(Image.fromarray(x.astype('uint8')).resize((1280,282)),(0,290))
st.paste(R('apat_mark.svg',280,280,'white'),(20,590)); st.paste(R('apat_logo_white.svg',900,198,'#12305a'),(340,630)); st.save(S+'logo_cmp.jpg',quality=90)
Image.open(io.BytesIO(cairosvg.svg2png(url='assets/brand/apat_mark.svg',output_width=512,output_height=512))).save('video/public/assets/brand/apat_mark.png')
