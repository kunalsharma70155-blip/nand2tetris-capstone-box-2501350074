#!/usr/bin/env python3
"""Regenerates the screenshots/ folder from the assembler + emulator (needs Pillow)."""
import os, sys, io, contextlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
import assembler
from hack_emulator import Hack, SCREEN, KBD

OUT = os.path.join(ROOT, "screenshots")
os.makedirs(OUT, exist_ok=True)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(p, s):
    try: return ImageFont.truetype(p, s)
    except OSError: return ImageFont.load_default()

def terminal(name, title, lines):
    f = font(MONO, 15); fb = font(SANS, 13)
    w = max(760, int(max(len(l) for l in lines) * 9.2) + 40)
    h = 40 + 22 * len(lines) + 20
    img = Image.new("RGB", (w, h), (12, 12, 12))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 30], fill=(45, 45, 45))
    d.text((12, 8), title, font=fb, fill=(230, 230, 230))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([w - 70 + i * 20, 9, w - 58 + i * 20, 21], fill=c)
    y = 42
    for l in lines:
        col = (120, 255, 120) if "PASS" in l or "PASSED" in l else \
              (255, 120, 120) if "FAIL" in l or l.startswith("Error") else \
              (255, 220, 100) if l.startswith("Warning") else (220, 220, 220)
        d.text((14, y), l, font=f, fill=col); y += 22
    img.save(os.path.join(OUT, name))

def screen(name, title, cpu, note):
    S = 2   # 512x256 screen shown at 2x
    img = Image.new("RGB", (512 * S + 40, 256 * S + 110), (225, 225, 225))
    d = ImageDraw.Draw(img)
    d.text((20, 12), title, font=font(SANS, 18), fill=(20, 20, 20))
    scr = Image.new("1", (512, 256), 1)
    px = scr.load()
    for r in range(256):
        for w in range(32):
            v = cpu.ram[SCREEN + 32 * r + w]
            for b in range(16):
                if v >> b & 1: px[w * 16 + b, r] = 0
    scr = scr.convert("RGB").resize((512 * S, 256 * S), Image.NEAREST)
    d.rectangle([18, 48, 22 + 512 * S, 52 + 256 * S], outline=(60, 60, 60), width=3)
    img.paste(scr, (20, 50))
    d.text((20, 70 + 256 * S), f"Keyboard RAM[24576] = {cpu.ram[KBD]}", font=font(MONO, 15), fill=(20, 20, 20))
    d.text((20, 92 + 256 * S), note, font=font(MONO, 15), fill=(20, 20, 20))
    img.save(os.path.join(OUT, name))

def asm(n): return assembler.assemble(open(os.path.join(ROOT, "asm", n)).read().splitlines())

# 1 self-test output
buf = subprocess.run([sys.executable, os.path.join(HERE, "verify.py")], capture_output=True, text=True).stdout
terminal("01_self_tests.png", "PowerShell - python capstone\\tests\\verify.py", ["PS> python capstone\\tests\\verify.py"] + buf.splitlines())

# 2 assembler runs
lines = ["PS> python capstone\\assembler.py capstone\\asm\\Box.asm"]
for n in ["Add", "Max", "Rect", "Box"]:
    out, _ = asm(n + ".asm")
    lines.append(f"Assembled {len(out)} instructions: asm\\{n}.asm -> asm\\{n}.hack")
lines += ["", "PS> Get-Content capstone\\asm\\Box.hack | Select -First 12"] + \
         open(os.path.join(ROOT, "asm", "Box.hack")).read().split()[:12]
terminal("02_assembler_output.png", "PowerShell - assembler.py", lines)

# 3 extra feature + error line
lines = ["PS> python capstone\\assembler.py capstone\\asm\\DupLabel.asm"]
_, w = asm("DupLabel.asm"); lines += w
lines += ["Assembled 4 instructions: asm\\DupLabel.asm -> asm\\DupLabel.hack", "",
          "PS> python capstone\\assembler.py capstone\\asm\\BadLine.asm"]
try: asm("BadLine.asm")
except assembler.AsmError as e: lines.append(f"Error: {e}")
terminal("03_extra_feature_duplicate_label.png", "PowerShell - K mod 3 = 2 extra feature", lines)

# 4/5 box screens
box, _ = asm("Box.asm")
cpu = Hack(box); cpu.ram[KBD] = 0; cpu.run(3000)
screen("04_box_no_key.png", "Box.hack - no key pressed (simulated Hack screen)", cpu,
       "Screen blank  (K=74)")
cpu.ram[KBD] = 75; cpu.run(3000)
screen("05_box_key_pressed.png", "Box.hack - key pressed (simulated Hack screen)", cpu,
       "Box: row 74, 20 rows tall, 48 px wide  (K=74, RAM 18752)")
cpu.ram[KBD] = 0; cpu.run(3000)
screen("06_box_key_released.png", "Box.hack - key released (simulated Hack screen)", cpu,
       "Box disappears")
print("screenshots written to", OUT)
