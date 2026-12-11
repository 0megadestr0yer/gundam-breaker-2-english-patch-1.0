"""mkyml.py <orig elf> <patched elf> <out yml> <PPU hash>: RPCS3 patch from the byte differences (be32 words)."""
import sys, struct
a = open(sys.argv[1], 'rb').read(); b = open(sys.argv[2], 'rb').read()
phoff, = struct.unpack('>Q', a[0x20:0x28])
segs = []
for i in range(struct.unpack('>H', a[0x38:0x3a])[0]):
    o = phoff + i * 0x38
    t, f, off, va, pa, fs = struct.unpack('>IIQQQQ', a[o:o+40])
    if t == 1 and fs: segs.append((off, va, fs))
def vaddr(fo):
    for off, va, fs in segs:
        if off <= fo < off + fs: return va + fo - off
lines = []
for o in range(0, len(a), 4):
    if a[o:o+4] != b[o:o+4]:
        lines.append(f'      - [ be32, 0x{vaddr(o):08X}, 0x{struct.unpack(">I", b[o:o+4])[0]:08X} ]')
y = f'''Version: 1.2

{sys.argv[4]}:
  "English startup prompt":
    Games:
      "Gundam Breaker 2":
        BLAS50770: [ All ]
    Author: "GB2 English Patch"
    Patch Version: 1.0
    Notes: "Startup dialect prompt: Choose which button to press / This is English / This is Not"
    Patch:
''' + '\n'.join(lines) + '\n'
open(sys.argv[3], 'w', encoding='utf8', newline='\n').write(y)
print(len(lines), 'words'); print(y)
