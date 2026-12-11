import sys, struct
sys.path.insert(0, '.')
from gdat import parse

path, typ = sys.argv[1], int(sys.argv[2], 16)
idx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
maxb = int(sys.argv[4]) if len(sys.argv) > 4 else 512
n, ents = parse(path)
es = [e for e in ents if e[0] == typ]
e = es[idx]
with open(path, 'rb') as f:
    f.seek(e[2]); d = f.read(e[3])
print(f'{e[1]:08X} size {e[3]}')
for i in range(0, min(len(d), maxb), 16):
    c = d[i:i+16]
    print(f'{i:06X} ' + ' '.join(f'{b:02X}' for b in c).ljust(48) + ' ' + ''.join(chr(b) if 32 <= b < 127 else '.' for b in c))
