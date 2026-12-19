import sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

screens = [Image.open(p).convert("RGB") for p in sorted(Path("screens").glob("*.png"))]
name = Path("name.txt").read_text(encoding="utf-8").strip()
accent = Image.open("swatch.png").getpixel((0,0))
starts = [60 + round(270*i/len(screens)) for i in range(len(screens))] + [330]
font = next(f for size in range(132,43,-2)
            if (f := ImageFont.truetype("title.ttf",size)).getlength(name) <= 864)
rate = 48000
audio = np.zeros(15*rate)
def bell(frame,hz,volume):
    offset = frame*1600
    a = audio[offset:offset+rate]
    t = np.arange(len(a))/rate
    env = (1-np.exp(-230*t))*np.exp(-6*t)*np.minimum(1,(1-t)*60)
    a += volume*env*(np.sin(2*np.pi*hz*t)+0.18*np.sin(4*np.pi*hz*t))
for i,at in enumerate([0]+starts):
    bell(at,[440,554.37,659.25,880,659.25,554.37,440][i],0.30)
for hz in (220,329.63,554.37):
    bell(405,hz,0.18)
with wave.open("score.wav","wb") as f:
    f.setparams((1,2,rate,0,"NONE","PCM"))
    f.writeframes((np.clip(audio,-1,1)*32767).astype("<i2").tobytes())

def ease(x):
    x = max(0,min(1,x))
    return x*x*(3-2*x)

def phone(im,cx,cy,w,h,opacity):
    img = ImageOps.contain(im,(round(w),round(h)),Image.Resampling.LANCZOS)
    rim = max(6,round(img.width*0.018))
    card = Image.new("RGBA",(img.width+2*rim,img.height+2*rim))
    ImageDraw.Draw(card).rounded_rectangle((0,0,card.width-1,card.height-1),
        radius=rim*2,fill="#12131a",outline="#a7adbc",width=2)
    card.paste(img,(rim,rim))
    if opacity < 1:
        card.putalpha(card.getchannel("A").point(lambda v: round(v*opacity)))
    canvas.alpha_composite(card,(round(cx-card.width/2),round(cy-card.height/2)))

for n in range(450):
    canvas = Image.new("RGBA",(1080,1920))
    if n < 60 or n >= 405:
        j = n if n < 60 else n-405
        k = ease((j+1)/10)
        alpha = round(255*k*(ease((59-n)/9) if n < 60 else 1))
        y = round(935+34*(1-k))
        pen = ImageDraw.Draw(canvas)
        pen.text((540,y),name,font=font,anchor="mm",fill=(255,255,255,alpha))
        span = round(110*ease((j+1)/17))
        pen.rounded_rectangle((540-span,y+104,540+span,y+110),3,fill=(*accent,alpha))
    elif n < 330:
        i = max(i for i,v in enumerate(starts) if v<=n)
        j, length = n-starts[i], starts[i+1]-starts[i]
        u = ease(j/(length-1))
        k = ease((j+1)/7)
        scale = 0.94+0.06*u
        phone(screens[i],540,960+44*(1-k),780*scale,1440*scale,k*ease((length-j)/6))
    else:
        group = screens[:3]
        k = ease((n-329)/16)
        opacity = k*ease((405-n)/8)
        if len(group)==1:
            phone(group[0],540,960,780-156*k,1440-288*k,opacity)
        elif len(group)==2:
            for i,im in enumerate(group):
                phone(im,540+(2*i-1)*232*k,960,426,1120,opacity)
        else:
            for im,side in zip(group[1:],(-1,1)):
                phone(im,540+side*300*k,960,360,890,opacity)
            phone(group[0],540,960,454,1090,opacity)
    sys.stdout.buffer.write(canvas.tobytes())