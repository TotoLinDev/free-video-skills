# Free Video Skills for ILMUcode

Three open-source Agent Skills that turn everyday material — app screenshots, a GitHub repository, a resume — into polished vertical videos. **100% local, free, no API key required.** No paid services, no uploads: every frame is rendered on your own machine with Python, Pillow and FFmpeg.

| Skill | Input | Output | For |
| --- | --- | --- | --- |
| [app-launch-cinematic-free](skills/app-launch-cinematic-free/) | 1–5 app screenshots | 15-second launch film with brand-colored light and an original score | App & indie developers |
| ![](skills/app-launch-cinematic-free/media/demo.gif) | | | |
| [github-repo-to-video](skills/github-repo-to-video/) | GitHub URL or local repo | 15–30 second project trailer with terminal, scrolling code and animated badges | Open-source authors |
| ![](skills/github-repo-to-video/media/demo.gif) | | | |
| [resume-to-portfolio-video](skills/resume-to-portfolio-video/) | PDF or Markdown resume | 30-second introduction video, contact details hidden | Job seekers |
| ![](skills/resume-to-portfolio-video/media/demo.gif) | | | |

## Why these skills

Every skill in this collection follows the same principles:

- **Free by design.** Zero API calls, zero accounts, zero keys. Only open-source tools: Python 3.10+, Pillow, NumPy, PyMuPDF and FFmpeg.
- **You approve before it renders.** Each skill produces a storyboard or proof first. Nothing is final until you confirm it — and the renderer refuses to run on unapproved changes.
- **Your data stays local.** Screenshots, repositories and resumes never leave your machine. Resume parsing even auto-hides phone numbers and emails before display.
- **Faithful output.** Real UI pixels, real code lines, real resume text. Nothing is invented, simulated or AI-hallucinated.

## Install

Copy a skill folder into your skills directory:

```sh
git clone https://github.com/TotoLinDev/free-video-skills.git
mkdir -p ~/.agents/skills
cp -R free-video-skills/skills/app-launch-cinematic-free ~/.agents/skills/
```

Each skill is also self-contained: the complete rendering code is embedded in its `SKILL.md`, so a single file is enough to install it.

## Requirements

- Python 3.10+
- Pillow 10+ (`pip install pillow`)
- NumPy (app-launch-cinematic-free only)
- PyMuPDF (resume-to-portfolio-video only)
- FFmpeg with libx264 and AAC (`brew install ffmpeg` on macOS)

## Credits

Built by [TotoLinDev](https://github.com/TotoLinDev) — student developer, UKM. The launch-video pipeline was proven in the Jom Bina hackathon (SplitLah, an AA bill-splitting app) before being generalized here.

If a skill saves you time, a star on this repo helps others find it.
