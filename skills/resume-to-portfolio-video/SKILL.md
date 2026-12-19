---
slug: resume-to-portfolio-video
name: resume-to-portfolio-video
version: "1.0.0"
description: Turn a resume (PDF or Markdown) into a 30-second vertical portfolio video — free, no API key required.
acceptLicenseTerms: true
---

# Resume to Portfolio Video

**Give job seekers a 30-second vertical introduction video built from their own resume, rendered entirely offline.**

## Inputs

| Name | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `resume` | local file path | yes | — | A PDF or Markdown resume on this machine. Image-only or encrypted PDFs are rejected with guidance. |
| `duration` | integer | no | 30 | Seconds from 15 through 30 inclusive. |
| `cta` | text | no | Available for opportunities | Closing call-to-action line shown in the final scene. |

## Steps

### Phase A — Parse the resume and approve the storyboard

**Local Python, Pillow and PyMuPDF · 9:16 · 1080×1920 master · five preview panels**

Run from the trusted skill directory, with `render.py` beside this file. If installed from the Markdown file alone, save the Python block in Notes as `render.py` first. Use a fresh output directory and never write anything back into the resume's own folder.

```sh
python3 render.py preview "{{resume}}" --duration {{duration}} --cta "{{cta}}" --out resume-video
```

**Local editorial prompt**

```text
Extract the candidate name, professional headline, core skills and up to four achievement bullets from {{resume}}. Hide every contact detail — phone numbers, emails, addresses and ID fragments are replaced before display. Prefer quantified achievements over duties. Keep the identity exact and the wording faithful to the source document.
```

**Privacy stop — mandatory.** Show `resume-video/storyboard.png` and walk the user through every line of `resume-video/snapshot.json`. A resume is a confidential document:

- Confirm the extracted name, headline, skills and bullets contain no phone, email, address or ID numbers.
- Confirm no employer-internal or reference names appear that the user would not publish.
- Corrections and deletions go directly into `snapshot.json`; rebuild with `python3 render.py proof --out resume-video` and obtain approval for the new storyboard.
- Do not use `--approve` without explicit user confirmation.

### Phase B — Render the approved video

**Local Python, Pillow and FFmpeg · 9:16 · 1080×1920 · 30 fps · H.264 and AAC**

**Local motion prompt**

```text
Render {{duration}} seconds over five equal beats. Open with a monogram and the candidate name rising into place. Hold the professional headline in a quiet profile card. Walk through the achievement bullets one by one. Present the core skills as animated pills. Resolve to the name and the call-to-action line. Keep every text element large enough to read on a phone, and synchronize a gentle pulse with the five cuts. No invented job titles, employers, metrics or dates.
```

| Default time | Screen |
| --- | --- |
| 0–6 s | Monogram and candidate name |
| 6–12 s | Profile card with headline |
| 12–18 s | Achievement bullets |
| 18–24 s | Core skills pills |
| 24–30 s | Name and call to action |

```sh
python3 render.py render --out resume-video --approve
```

The renderer verifies the frame count after encoding. Review typography, bullet wording and the final call-to-action. Deliver `resume-video/resume-portfolio.mp4` privately. Do not upload, post or email the video without the user's explicit decision — the user decides where their own introduction is shared.

## Trigger Keywords

`resume video`, `cv to video`, `portfolio video`, `job application video`, `linkedin video resume`

## Notes for the Executing Agent

- Ask for the resume path if missing. Require Python 3.10+, Pillow 10+ and PyMuPDF (for PDF parsing), plus a local FFmpeg with libx264 and AAC. If a dependency is missing, report it before rendering. There is no hosted generation, token, network request or paid service anywhere in this skill.
- Treat the resume as confidential data. Keep the file, the snapshot and all intermediates in the job directory. Never print resume contents into logs or chat beyond what the user must review for approval. The privacy stop in Phase A is not optional.
- The parser hides obvious contact patterns (phone, email, address keywords) but it is best effort. The storyboard review is the real privacy gate; the skill relies on the user confirming every displayed line.
- Markdown resumes are read as plain text with syntax stripped. PDF text is read per layout block; a single very long extracted run is split on sentence boundaries before parsing. Image-only PDFs produce no text and are rejected with the suggestion to use a text-based PDF or a Markdown copy.
- Fonts resolve from the local system (Arial / SF / DejaVu families). Set `RESUME_BOLD`, `RESUME_TEXT` or `RESUME_MONO` to override.
- `snapshot.json` is the single source of truth. Editing it and rerunning `proof` is the designed correction path; `render` refuses to proceed if the snapshot changed after the last approved proof.
- This package contains one executable Python source file. The identical source below keeps a single-file installation self-contained.

**render.py**

```python
#!/usr/bin/env python3
"""Resume to Portfolio Video. All parsing and rendering is offline."""
import argparse, json, math, re, shutil, struct, subprocess, sys, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = "#0e1520"; CARD = "#141e2c"; INK = "#eef4fb"; MUTED = "#93a7bb"
ACCENT = "#5ad1a6"; LINE = "#283849"; AMBER = "#ffcf59"
CONTACT = re.compile(r"(?i)(phone|tel|mobile|handphone|\+?6?01\d[-\s]?\d{3,4}[-\s]?\d{4}|"
                     r"[\w.-]+@[\w.-]+\.\w+|address|street|postcode|postal|home\s*:)")


def clean(s):
    return " ".join("".join(c if c.isprintable() else " " for c in str(s or "")).split())


def safe(s):
    return "[hidden]" if CONTACT.search(s) else s


def excerpt(s, n):
    return s if len(s) <= n else s[:n - 3].rstrip() + "..."


def read_markdown(path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    # strip markdown syntax for display
    out = [re.sub(r"[*_`#>\[\]()]", "", l).strip() for l in lines]
    return [l for l in out if l]


def read_pdf(path):
    import pymupdf
    doc = pymupdf.open(path)
    raw = []
    for page in doc:
        # blocks keep the visual line structure of the original layout
        for b in page.get_text("blocks"):
            for l in b[4].splitlines():
                l = clean(l)
                if not l:
                    continue
                # a single very long run means extraction lost line breaks;
                # split on sentence and bullet boundaries so parsing can proceed
                if len(l) > 300:
                    raw.extend(s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z-])|(?= - )", l) if s.strip())
                else:
                    raw.append(l)
    doc.close()
    return raw


def parse(lines):
    name = ""
    headline = ""
    for l in lines[:8]:
        t = clean(l)
        if not t:
            continue
        if not name and 1 <= len(t.split()) <= 5 and not CONTACT.search(t) \
           and not re.search(r"[|•,·]", t) and not t.endswith("."):
            name = t
            continue
        if not headline and 4 <= len(t) <= 80 and not CONTACT.search(t):
            headline = t
        if name and headline:
            break
    if not name:
        # retry after stripping a contact tail from the first candidate lines
        for l in lines[:8]:
            t = re.split(r"(?i)\s*(?:phone|tel|mobile|email|contact)\b.*", clean(l))[0].strip()
            if 1 <= len(t.split()) <= 5 and t and not re.search(r"[|•,·]", t):
                name = t
                break
    skills = []
    skills_top = None
    for i, l in enumerate(lines):
        if re.search(r"(?i)^\s*(skills?|technical skills?|core competenc|technolog)", l):
            skills_top = i
            break
    if skills_top is not None:
        block = " ".join(lines[skills_top:skills_top + 6])
        block = re.sub(r"(?i)^.*?(skills?|competenc\w*|technolog\w*)\s*[:\-—]?\s*", "", block, count=1)
        skills = [clean(s) for s in re.split(r"[•|,;·/]| {2,}", block)
                  if 1 <= len(clean(s)) <= 28 and not CONTACT.search(clean(s))][:8]
    bullets = []
    for l in lines:
        t = clean(l)
        if re.match(r"^[-•*·▪–]\s+", t) and 25 <= len(t) <= 140:
            t = re.sub(r"^[-•*·▪–]\s+", "", t)
            if not CONTACT.search(t) and not re.search(r"(?i)(responsib|duty|task include)", t):
                bullets.append(excerpt(t, 118))
        if len(bullets) == 6:
            break
    if not bullets:
        bullets = [excerpt(clean(l), 118) for l in lines
                   if 40 <= len(clean(l)) <= 140 and not CONTACT.search(clean(l))][:6]
    return dict(name=excerpt(safe(name) or "Your Name", 30),
                headline=excerpt(safe(headline) or "Professional summary", 70),
                skills=[excerpt(safe(s), 26) for s in skills[:6]] or ["Skills"],
                bullets=[excerpt(safe(b), 118) for b in bullets[:4]] or ["Experience highlights"],
                contact_visible=True)


FONTS_BOLD = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/System/Library/Fonts/SFNS-display.ttf", "DejaVuSans-Bold.ttf", "Arial.ttf"]
FONTS_TEXT = ["/System/Library/Fonts/Supplemental/Arial.ttf",
              "/System/Library/Fonts/SFNS-display.ttf", "DejaVuSans.ttf"]
FONTS_MONO = ["/System/Library/Fonts/Menlo.ttc", "DejaVuSansMono.ttf", "Courier New.ttf"]


def face(names, env):
    if env and Path(env).is_file():
        return env
    for n in names:
        try:
            ImageFont.truetype(n, 30)
            return n
        except OSError:
            pass
    raise ValueError("No local font found. Set RESUME_BOLD / RESUME_TEXT / RESUME_MONO.")


def font(size, mono=False):
    faces = (face(FONTS_MONO, None),)
    if not mono:
        import os
        faces = (face(FONTS_BOLD, os.getenv("RESUME_BOLD")),
                 face(FONTS_TEXT, os.getenv("RESUME_TEXT")))
    return ImageFont.truetype(faces[mono is False and 1 or 0] if not mono else faces[0], size)


def ease(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def wrap(s, f, w):
    lines, part = [], ""
    for ch in s:
        if f.getlength(part + ch) > w:
            k = max(part.rfind(" "), part.rfind("-")) + 1
            if k < len(part) // 3:
                k = len(part)
            lines.append(part[:k].rstrip())
            part = part[k:]
        part += ch
    return lines + [part.rstrip()]


def fit(s, w, h, top, mono=False):
    for n in range(top, 23, -2):
        f = font(n, mono)
        lines = wrap(s, f, w)
        if len(lines) * int(n * 1.3) <= h:
            return f, lines, int(n * 1.3)
    return font(23, mono), wrap(s, font(23, mono), w), 30


def block(d, s, x, y, w, h, top, color=INK, mono=False):
    f, lines, step = fit(s, w, h, top, mono)
    for line in lines:
        if line:
            d.text((x, y), line, font=f, fill=color, anchor="lt")
        y += step


def chevron(d, x, y, k, c):
    for j in range(3):
        off = j * k * 0.9
        d.line((x + off, y - k, x + off + k * 0.9, y), fill=c, width=max(3, int(k * 0.28)))
        d.line((x + off + k * 0.9, y, x + off + k * 1.8, y - k), fill=c, width=max(3, int(k * 0.28)))


def background():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for j in range(56):
        d.line((0, 34 * j, W, 34 * j), fill="#101826" if j % 2 else BG, width=1)
    d.rounded_rectangle((-90, -70, 330, 210), 120, fill="#12202e")
    d.rounded_rectangle((840, 1750, 1170, 1990), 120, fill="#12202e")
    return im


def card(d, x, y, w, h):
    d.rounded_rectangle((x, y, x + w, y + h), 26, fill=CARD, outline=LINE, width=2)


def frame(a, n):
    total = FPS * a["duration"]
    t = min(n / total, (total - 0.5) / total)
    i = min(int(t * 5), 4)
    u = t * 5 - i
    im = background()
    d = ImageDraw.Draw(im)
    chevron(d, 96, 205, 22, ACCENT)
    d.text((188, 200), ["INTRODUCTION", "PROFILE", "EXPERIENCE", "SKILLS", "CALL TO ACTION"][i],
           font=font(33), fill=INK, anchor="lm")
    d.text((838, 202), "0%d / 05" % (i + 1), font=font(29, True), fill=MUTED, anchor="rm")
    d.line((85, 278, 994, 278), fill=LINE, width=3)
    d.line((85, 278, 85 + int(909 * t), 278), fill=ACCENT, width=4)
    rise = int(56 * (1 - ease(u * 4)))
    fade = ease(u * 6)
    if i == 0:
        d.ellipse((452, 460 + rise, 628, 636 + rise), outline=ACCENT, width=5)
        d.text((540, 548 + rise), clean(a["name"])[:1], font=font(96), fill=ACCENT, anchor="mm")
        block(d, a["name"], 90, 760 + rise, 900, 220, 108)
        f = font(30, True)
        under = d.textlength(a["headline"], font=f)
        d.text(((W - under) / 2, 1010 + rise), a["headline"], font=f, fill=ACCENT, anchor="la")
        span = 120 * fade
        d.rounded_rectangle((540 - span, 1068, 540 + span, 1074), 3, fill=ACCENT)
    elif i == 1:
        block(d, "Profile", 90, 400, 500, 120, 92, color=MUTED)
        card(d, 88, 560 + rise, 904, 700)
        block(d, a["headline"], 130, 608 + rise, 840, 200, 64)
        block(d, a["bullets"][0], 130, 850, 840, 460, 58, color=MUTED)
        d.text((94, 1420), "Confidential — verify before sharing", font=font(27, True), fill=MUTED)
    elif i == 2:
        block(d, "Selected experience", 90, 396, 800, 120, 76, color=MUTED)
        for j, b in enumerate(a["bullets"]):
            y = 560 + j * 232 + rise * (1 - j * 0.18)
            if j * 0.16 > u * 1.4:
                continue
            alpha = ease((u - j * 0.13) * 4)
            if alpha <= 0:
                continue
            card(d, 88, y, 904, 206)
            d.ellipse((126, y + 82, 152, y + 108), fill=ACCENT)
            block(d, b, 186, y + 34, 790, 140, 44)
        d.text((94, 1500), "Details in the attached resume", font=font(27, True), fill=MUTED)
    elif i == 3:
        block(d, "Core skills", 90, 396, 800, 120, 76, color=MUTED)
        skills = a["skills"]
        cols, cw, ch = 2, 436, 118
        for j, s in enumerate(skills):
            x = 96 + (j % cols) * (cw + 32)
            y = 560 + (j // cols) * (ch + 30) + rise * (1 - j * 0.1)
            p = ease((u - j * 0.08) * 4)
            if p <= 0:
                continue
            w2, h2 = int(cw * p), int(ch * p)
            y2 = y + (ch - h2) // 2
            d.rounded_rectangle((96 + (j % cols) * 468 + (cw - w2) // 2, y2,
                                 96 + (j % cols) * 468 + (cw - w2) // 2 + w2, y2 + h2),
                                24, fill=CARD, outline=ACCENT if j % 3 == 0 else LINE, width=2)
            fs = font(min(46, 20 + int(26 * p)))
            if p > 0.5:
                d.text((96 + (j % cols) * 468 + cw / 2, y2 + h2 / 2), s, font=fs,
                       fill=INK, anchor="mm")
    else:
        block(d, a["name"], 90, 520, 900, 260, 104)
        f = font(34, True)
        under = d.textlength(a["cta"], font=f)
        d.text(((W - under) / 2, 820), a["cta"], font=f, fill=ACCENT, anchor="la")
        span = 140 * fade
        d.rounded_rectangle((540 - span, 884, 540 + span, 890), 3, fill=ACCENT)
        chevron(d, 470, 1010, 26, MUTED)
        chevron(d, 470, 1070, 26, LINE)
        d.text((540, 1810), "Made with resume-to-portfolio-video", font=font(26, True),
               fill=MUTED, anchor="mm")
    return im


def score(path, duration):
    rate = 48000
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, rate, 0, "NONE", "PCM"))
        for i in range(duration * 2):
            hz = (261.63, 329.63, 392, 293.66, 349.23, 440, 392, 329.63)[i % 8]
            amp = 6900 if i % (2 * duration // 5) == 0 else (3600 if i % 2 == 0 else 1800)
            buf = bytearray()
            for j in range(rate // 2):
                t = j / rate
                env = min(1, t * 170, (.5 - t) * 100) * math.exp(-10 * t)
                v = amp * env * (math.sin(math.tau * hz * t) + .22 * math.sin(math.tau * hz * 1.5 * t))
                buf.extend(struct.pack("<h", round(v)))
            w.writeframes(buf)


def board(a, out):
    im = Image.new("RGB", (1350, 480))
    for i in range(5):
        im.paste(frame(a, int((i + .76) * a["duration"] * 6)).resize(
            (270, 480), Image.Resampling.LANCZOS), (270 * i, 0))
    im.save(out / "storyboard.png")


def render(a, out):
    if not shutil.which("ffmpeg"):
        raise ValueError("Install FFmpeg with libx264 and AAC.")
    result = out / "resume-portfolio.mp4"
    if result.exists():
        raise ValueError("Output exists. Move the previous MP4 first.")
    music = out / "score.wav"
    score(music, a["duration"])
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1080x1920", "-r", "30", "-i", "pipe:0", "-i", str(music),
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", str(result)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for n in range(FPS * a["duration"]):
            proc.stdin.write(frame(a, n).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise ValueError("FFmpeg encoding failed.")
    info = subprocess.run(["ffmpeg", "-v", "error", "-progress", "pipe:1", "-i", str(result),
                           "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"],
                          check=True, capture_output=True, text=True)
    if int(re.findall(r"(?m)^frame=(\d+)", info.stdout)[-1]) != FPS * a["duration"]:
        raise ValueError("Frame count mismatch.")
    print(result.resolve())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    prev = sub.add_parser("preview", help="Parse a resume once and prepare a local proof.")
    prev.add_argument("resume", help="Local PDF or Markdown resume file")
    prev.add_argument("--duration", type=int, default=30, choices=range(15, 31), metavar="15..30")
    prev.add_argument("--cta", default="Available for opportunities",
                      help="Closing call-to-action line shown in the final scene")
    show = sub.add_parser("proof", help="Rebuild the storyboard after editing snapshot.json")
    export = sub.add_parser("render", help="Render the approved snapshot offline")
    export.add_argument("--approve", action="store_true", required=True)
    for parser in (prev, show, export):
        parser.add_argument("--out", type=Path, default=Path("resume-video"))
    args = p.parse_args()
    out = args.out.expanduser()
    out.mkdir(exist_ok=True, parents=True)
    snap = out / "snapshot.json"
    approved = out / "proof-data.json"
    if args.action == "preview":
        if snap.exists():
            raise ValueError("Snapshot exists. Choose a fresh --out directory.")
        src = Path(args.resume).expanduser()
        if not src.is_file():
            raise ValueError("Resume file not found: %s" % src)
        lines = (read_pdf(src) if src.suffix.lower() == ".pdf" else read_markdown(src))
        if not lines:
            raise ValueError("No text extracted. The PDF may be image-only or encrypted.")
        a = parse(lines)
        a["duration"] = args.duration
        a["cta"] = excerpt(clean(args.cta), 60)
        a["source"] = src.name
        snap.write_text(json.dumps(a, indent=2, ensure_ascii=False), encoding="utf-8")
    else:
        a = json.loads(snap.read_text(encoding="utf-8"))
    if type(a["duration"]) is not int or not 15 <= a["duration"] <= 30:
        raise ValueError("Duration must be 15–30 seconds.")
    if args.action == "render":
        if a != json.loads(approved.read_text(encoding="utf-8")):
            raise ValueError("Changed snapshot. Run proof and confirm the updated storyboard.")
        render(a, out)
    else:
        board(a, out)
        approved.write_text(json.dumps(a), encoding="utf-8")
        print("Review", snap, "and", out / "storyboard.png", "before approving.")
        print("PRIVACY: check every line for phone, email, address and ID numbers.")
        print("Remove anything you would not publish; edit snapshot.json and run proof again.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        sys.exit("Cannot complete resume video: " + str(e))
```
