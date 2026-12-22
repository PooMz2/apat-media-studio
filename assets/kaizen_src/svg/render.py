import sys, glob, os, io
sys.path.insert(0,'/tmp/claude-1000/s/179226449277/scratchpad/kz/pylib')
import cairosvg
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); OUT='/home/administrator/Documents/KAIZEN/video/public/assets/kaizen/'
names=sys.argv[1:] or [os.path.basename(f)[:-4] for f in glob.glob(D+'/*.svg')]
for n in names:
    png=cairosvg.svg2png(url=f'{D}/{n}.svg', output_width=1000, output_height=1000)
    im=Image.open(io.BytesIO(png)).convert('RGBA'); box=im.getchannel('A').point(lambda v:255 if v>10 else 0).getbbox()
    im=im.crop((max(0,box[0]-8),max(0,box[1]-8),min(im.width,box[2]+8),min(im.height,box[3]+8)))
    im.save(OUT+n+'.png'); print(n, im.size)
