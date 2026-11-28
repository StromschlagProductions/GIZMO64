"""Build a separate C64 awakening candidate; never replace the released PRG."""
from pathlib import Path
import hashlib
import os
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/awakening-test'

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    prg = OUT/'GIZMO64-AWAKENING.PRG'
    mapfile = OUT/'GIZMO64-AWAKENING.map'
    subprocess.run([str(ROOT/'.local-tools/cc65/bin/cl65.exe'), '-t', 'c64',
        '-O', '-I', 'src', '-Wl', '-m,'+str(mapfile), '-o', str(prg),
        'src/main.c', 'src/ui.c', 'src/link.c', 'src/font.s',
        'src/display_assets.s', 'src/border_irq.s', 'src/bitmap_blit.s',
        'src/keyboard_matrix.s'], cwd=ROOT, check=True)
    match = re.findall(r'^BSS\s+[0-9A-F]{6}\s+([0-9A-F]{6})\s+',
                       mapfile.read_text(), re.M)
    assert len(match)==1 and int(match[0],16)<0x8000
    env=os.environ.copy(); env['GIZMO_PRG_PATH']=str(prg)
    subprocess.run([sys.executable,'tests/prg_test.py'],cwd=ROOT,env=env,check=True)
    print(prg, hashlib.sha256(prg.read_bytes()).hexdigest(), 'BSS $'+match[0])

if __name__=='__main__':
    main()
