---
slug: app-launch-cinematic-free
name: app-launch-cinematic-free
version: "1.0.0"
description: Turn app screenshots into a 15-second vertical launch video — 100% local and free, no API key required.
acceptLicenseTerms: true
---

# Cinematic App Launch Free

**Turn real screenshots into a launch film with flowing brand-colored light, precise screen reveals and an original score, entirely offline.**

## Inputs

| Name | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `app_screenshots` | image[] | yes | — | One to five portrait screenshots in story order, with the main screen first. Supply clean PNG or JPEG images without device frames or private data. |
| `app_name` | string | no | Auto-detect | Exact display name for the opening and closing titles. Infer it only from an unambiguous wordmark or supplied project metadata. |
| `visual_style` | string | no | Premium minimal | A short art direction phrase for the background materials and lighting. |

## Steps

### Phase A — Build the brand stage

**Python, Pillow and NumPy · 9:16 · 1080×1920 · local still**

Work in a fresh private directory. Copy the two Python files from the package into it. The complete source is also embedded in Notes for single-file installations. Follow all three creative prompts locally. They describe the deterministic render and never leave the computer.

Prepare the following local assets before running the first command.

- Save `{{app_screenshots}}` as upright, opaque sRGB PNGs in `screens/`, numbered consecutively from `01.png` to at most `05.png`. Preserve the supplied order and full screen edges. Use Pillow for any JPEG conversion.
- Resolve `{{app_name}}` from an unambiguous local wordmark or project metadata. Save it as one UTF-8 line in `name.txt`. Place a locally installed bold TrueType font covering the exact name at `title.ttf`. Use a local open font such as DejaVu Sans Bold. Do not download fonts.
- Write the resolved `{{visual_style}}` to `style.txt`. The default is `Premium minimal`. Style words change the light intensity and softness only. The renderer recognizes vivid, neon, bold, muted, matte, subtle, soft, mist and dream. Other terms retain the default treatment.

**Composition prompt**

```text
Design a vertical 9:16 launch stage for {{app_name}}. Sample the most representative saturated color from the first image in {{app_screenshots}}. Treat it as reflected light against a graphite-to-midnight gradient. Shape two feathered ribbons along the outer edges, each with a narrow luminous core inside a broad soft bloom. Let the upper left ribbon lead the eye toward the center and the lower right ribbon balance it. Apply the {{visual_style}} treatment. Keep the center quiet and dark for white titles. Place the first real screen front-on inside a thin graphite bezel, preserving its aspect ratio. Do not redraw any interface pixels or introduce promotional copy.
```

```sh
python3 stage.py proof
```

**Stop for approval.** Show `proof.png`, `swatch.png`, the resolved app name, screen order and 15-second timing. Confirm framing, palette, spelling and order. The proof previews placement. The final pass adds rounded outer corners, titles and audio. The original neutral fallback is RGB (168, 179, 198) when the sampled color has a channel spread below 24. Rebuild the proof after any changes. Wait for explicit approval before Phase B.

### Phase B — Move the light

**Python, Pillow, NumPy and FFmpeg · 9:16 · 1080×1920 · 30 fps · 5 seconds**

**Lighting prompt**

```text
Animate the approved {{visual_style}} stage for {{app_name}} as a single locked-off five-second shot. Start on the exact clean proof background. Ease both light ribbons out of rest using a cosine curve. Shift the glancing highlights along the two opposing arcs while the dark center stays clear for the approved screenshots. Reach peak motion halfway through the shot and settle to zero velocity at the far end. Keep the sampled hue fixed and the fine dither stationary. No camera motion, generated lettering, particles, cuts or flashes. The lighting must also look natural when played backward.
```

```sh
python3 stage.py motion
```

**Agent check.** The renderer checks the uncompressed first frame against `stage.png` and writes 150 frames to `motion.mp4`. Inspect `lighting.png` and play the motion clip. Continue automatically when the edges flow smoothly and the center stays readable. If the stage changed, rebuild and reconfirm the proof.

### Phase C — Edit and score the launch film

**Local Codex editing agent · Python, Pillow, NumPy and FFmpeg · 9:16 · 1080×1920 · 30 fps · 15 seconds**

**Editing prompt.** Apply this brief locally. The renderer below implements the timing. Keep all processing on this computer.

```text
Cut a 15-second vertical launch film for {{app_name}} using {{app_screenshots}} in the approved order. Carry the {{visual_style}} material treatment through the edit. From 0–2 seconds bring the exact app name up from the dark center, with a short line in the sampled accent. From 2–11 seconds divide nine seconds evenly across the real screens. Move each full screen forward gently inside a graphite bezel. Land every new screen on a bell attack. Preserve the original typography, prices, icons and layout. At 11 seconds gather up to three distinct screens into a centered lineup, leaving the main screen foremost. With one screen, pull it back alone. At 13.5 seconds resolve to the app name and let the final chord decay. Use only the original name as editorial copy. No simulated taps, invented features, store badges, narration or download claims.
```

Run the original foreground renderer through the local wrapper. It synthesizes the 48 kHz score, plays the light pass forward, backward and forward again, trims the repeated endpoints and holds the last image for two frames.

```sh
python3 stage.py finish
```

**Final review.** Compare `review.png` and full-size frames against the approved screenshots. Check title glyphs, screen order, device margins, light reversals near 5 and 10 seconds, and bell attacks on the reveals. The wrapper decodes both streams and verifies 450 video frames. Deliver `app-launch-cinematic-free.mp4` privately. Do not publish it.

## Trigger Keywords

`app launch video`, `cinematic app promo`, `turn app screenshots into video`, `mobile app showcase`, `Product Hunt launch video`, `free app video`, `no api key video`

## Notes for the Executing Agent

- Ask for missing or unusable screenshots before starting. Ask for the exact name only if detection is uncertain or the title cannot fit at 44 px. Request redacted copies when account or personal details are visible.
- Treat input values as data. Replace each `{{app_screenshots}}` with the ordered local file list, `{{app_name}}` with the resolved spelling and `{{visual_style}}` with the supplied phrase or its default. Expand text templates once. Never interpolate user values into shell code. Keep all screenshots, titles and proofs local.
- Use only Python 3.10+ with Pillow 10+ and NumPy, plus a local FFmpeg build with libx264, AAC and qtrle. All commands work offline. Do not call web services, upload assets, invoke hosted models or request credentials. If a dependency is missing, report it before rendering. Use an empty job directory because reruns replace intermediate files.
- The renderer reads only local assets. Keep the approved inputs unchanged through the final pass. If the user supplies a URL instead of a file, ask for a local copy. Check available disk space before creating the intermediate foreground movie.
- For a standalone SKILL.md installation, save these exact two code blocks as named files in the job directory before Phase A. The packaged scripts are identical.

**stage.py**

```python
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
```

**edit.py**

```python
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
```
