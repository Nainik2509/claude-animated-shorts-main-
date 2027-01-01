import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; fs=sys.argv[2:]
ims=[Image.open(f).convert('RGB') for f in fs]
h=720; ims=[i.resize((int(i.width*h/i.height),h)) for i in ims]
W=sum(i.width for i in ims)+6*(len(ims)-1); M=Image.new('RGB',(W,h),(20,20,20)); x=0
for f,i in zip(fs,ims):
    M.paste(i,(x,0)); ImageDraw.Draw(M).text((x+6,6),f.split('/')[-1],fill=(255,255,0)); x+=i.width+6
M.save(out,quality=85)
