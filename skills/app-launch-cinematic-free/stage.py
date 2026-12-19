from pathlib import Path
import sys, subprocess as sp, wave, math
import numpy as np
from PIL import Image, ImageFont, ImageOps, ImageColor

mode=sys.argv[1]
assert mode in ("proof","motion","finish")
def ff(*args,**kw):
    return sp.run(["ffmpeg","-nostdin","-v","error","-y",*args],check=True,**kw)

def finish():
    out="app-launch-cinematic-free.mp4"
    with sp.Popen([sys.executable,"edit.py"],stdout=sp.PIPE) as proc:
        try:
            ff("-f","rawvideo","-pixel_format","rgba","-video_size","1080x1920",
               "-framerate","30","-i","pipe:0","-an","-c:v","qtrle","foreground.mov",stdin=proc.stdout)
        finally:
            proc.stdout.close()
        if proc.wait(): raise RuntimeError("Foreground render failed")
    with wave.open("score.wav","rb") as sound:
        assert sound.getframerate()==48000 and sound.getnframes()==720000
    graph=("[0:v]fps=30,trim=end_frame=150,setpts=PTS-STARTPTS,split=3[a][b][c];"
           "[b]trim=start_frame=1:end_frame=149,reverse,setpts=PTS-STARTPTS[r];"
           "[a][r][c]concat=n=3:v=1:a=0,fps=30,tpad=stop_mode=clone:stop=2[plate];"
           "[plate][1:v]overlay=0:0:shortest=1,format=yuv420p[out]")
    ff("-i","motion.mp4","-i","foreground.mov","-i","score.wav","-filter_complex",graph,
       "-map","[out]","-map","2:a:0","-t","15","-r","30","-c:v","libx264","-crf","17",
       "-preset","medium","-c:a","aac","-b:a","160k","-ar","48000","-movflags","+faststart",out)
    report=ff("-progress","pipe:1","-i",out,"-map","0:v:0","-map","0:a:0",
              "-f","null","-",capture_output=True,text=True).stdout.splitlines()
    assert [int(v[6:]) for v in report if v.startswith("frame=")][-1]==450
    ff("-i",out,"-vf","fps=1,scale=216:384,tile=5x3","-frames:v","1","review.png")

if mode=="finish":
    finish()
    sys.exit()

files=sorted(Path("screens").glob("*.png"))
assert 1<=len(files)<=5
assert [p.stem for p in files]==[f"{n:02}" for n in range(1,len(files)+1)]
for p in files:
    with Image.open(p) as im:
        assert im.height>im.width, f"Need a portrait screenshot for {p}"
        im.load()
name=Path("name.txt").read_text(encoding="utf-8").strip()
assert name and name.isprintable() and ImageFont.truetype("title.ttf",44).getlength(name)<=864
style=Path("style.txt").read_text(encoding="utf-8").strip().lower()
first=Image.open(files[0]).convert("RGB")
if mode=="proof":
    im=first.copy()
    im.thumbnail((160,320))
    colors=im.quantize(24).convert("RGB").getcolors(256)
    _,rgb=max(colors,key=lambda p:p[0]**0.55*(max(p[1])-min(p[1])))
    if max(rgb)-min(rgb)<24: rgb=(168,179,198)
    Image.new("RGB",(128,128),rgb).save("swatch.png")

rgb=np.array(Image.open("swatch.png").getpixel((0,0)),dtype=np.float32)
hue=rgb/max(1,rgb.max())
gain=1.20 if any(k in style for k in ("neon","vivid","bold")) else 0.76 if any(k in style for k in ("muted","matte","subtle")) else 1.0
spread=1.32 if any(k in style for k in ("soft","mist","dream")) else 1.0
x=np.linspace(0,1,540,dtype=np.float32)[None,:]
y=np.linspace(0,1,960,dtype=np.float32)[:,None]
base=np.array([5,7,14],np.float32)+(1-y[:,:,None])*np.array([4,6,9],np.float32)
base=base+(8+15*(x-.5)**2+12*(y-.5)**2)[:,:,None]*hue
noise=np.random.default_rng(7).uniform(-.65,.65,(960,540,1)).astype(np.float32)
def frame(n):
    u=.5-.5*math.cos(math.pi*n/149)
    def band(X,Y,p):
        d=X-(.034+.66*(Y-.32)**2+.054*np.sin(6*Y+2*p)+.055*p)
        spot=np.exp(-((Y-(.13+.60*p))/.30)**2)
        glow=np.exp(-(d/(.185*spread))**2)
        edge=np.exp(-(d/(.040*spread))**2)
        core=np.exp(-((d-.012)/.008)**2)
        return (.42+.58*spot)*(54*glow+47*edge+36*core)
    intensity=band(x,y,u)+.87*band(1-x,1-y,1-u)
    field=base+gain*intensity[:,:,None]*(.84*hue+.16)+noise
    return Image.fromarray(np.clip(field,0,255).astype(np.uint8)).resize((1080,1920),Image.Resampling.BICUBIC)

if mode=="proof":
    bg=frame(0)
    bg.save("stage.png")
    card=ImageOps.expand(ImageOps.contain(first,(780,1440),Image.Resampling.LANCZOS),12,"#15161b")
    bg.paste(card,((1080-card.width)//2,(1920-card.height)//2))
    bg.save("proof.png")
else:
    with sp.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pixel_format","rgb24",
                   "-video_size","1080x1920","-framerate","30","-i","pipe:0","-c:v","libx264",
                   "-crf","14","-pix_fmt","yuv420p","-an","motion.mp4"],stdin=sp.PIPE) as proc:
        for n in range(150):
            img=frame(n)
            if n==0 and img.tobytes()!=Image.open("stage.png").convert("RGB").tobytes():
                raise ValueError("Stage changed. Rebuild the proof for approval.")
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError("Lighting pass failed")
    ff("-i","motion.mp4","-vf","fps=1,scale=216:384,tile=5x1","-frames:v","1","lighting.png")
