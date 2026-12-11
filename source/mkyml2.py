"""mkyml2.py <base elf> <out yml> <PPU hash> <name>=<orig elf>|<patched elf> [...]
RPCS3 patch file with one named patch per (orig, patched) pair, as be32 writes of the differing words."""
import sys, struct

def segs_of(a):
    phoff, = struct.unpack('>Q', a[0x20:0x28]); out = []
    for i in range(struct.unpack('>H', a[0x38:0x3a])[0]):
        o = phoff + i * 0x38
        t, f, off, va, pa, fs = struct.unpack('>IIQQQQ', a[o:o+40])
        if t == 1 and fs: out.append((off, va, fs))
    return out

base = open(sys.argv[1], 'rb').read(); segs = segs_of(base)
def vaddr(fo):
    for off, va, fs in segs:
        if off <= fo < off + fs: return va + fo - off
notes = {'English startup prompt': 'Startup dialect prompt: Choose which button to press / This is English / This is Not',
         'Power mode stacking': 'Trans-Am, NT-D, EXAM, Hyper Mode and other speed-up modes stack: each extra mode '
                                'started while one is running applies the mode speed boost again (up to 3 extra) '
                                'and the timer keeps the longer of the two.'}
y = f'Version: 1.2\n\n{sys.argv[3]}:\n'
for arg in sys.argv[4:]:
    name, pair = arg.split('=', 1); o, p = pair.split('|')
    a = open(o, 'rb').read(); b = open(p, 'rb').read()
    lines = [f'      - [ be32, 0x{vaddr(i):08X}, 0x{struct.unpack(">I", b[i:i+4])[0]:08X} ]'
             for i in range(0, len(a), 4) if a[i:i+4] != b[i:i+4]]
    y += f'''  "{name}":
    Games:
      "Gundam Breaker 2":
        BLAS50770: [ All ]
    Author: "GB2 English Patch"
    Patch Version: 1.0
    Notes: "{notes.get(name, '')}"
    Patch:
''' + '\n'.join(lines) + '\n'
    print(name, len(lines), 'words')
open(sys.argv[2], 'w', encoding='utf8', newline='\n').write(y)
