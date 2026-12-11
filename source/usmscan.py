"""usmscan.py <file.usm>...: count CRI USM chunk types (@SFV video, @SFA audio, @SBT subtitles, @CUE)."""
import sys, struct, collections
for p in sys.argv[1:]:
    c = collections.Counter(); sbt = []
    with open(p, 'rb') as f:
        while True:
            h = f.read(8)
            if len(h) < 8: break
            sig, size = h[:4], struct.unpack('>I', h[4:])[0]
            c[sig] += 1
            body = f.read(size)
            if sig == b'@SBT' and len(sbt) < 5:
                sbt.append(body[:200])
    print(p.split('\\')[-1], dict((k.decode('latin1'), v) for k, v in c.items()))
    for s in sbt: print('  SBT', s)
