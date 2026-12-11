"""fields.py lo hi : list reflection (offset, name) pairs in dis.txt between addresses."""
import sys, re
lo, hi = int(sys.argv[1], 16), int(sys.argv[2], 16)
last_off = None; pend = 0
for line in open(r'.\dis.txt', encoding='utf8'):
    a = int(line[:8], 16)
    if a < lo: continue
    if a > hi: break
    m = re.search(r'li r4, (0x[0-9a-f]+|\d+)$', line.strip())
    if m: last_off = int(m.group(1), 0); continue
    m = re.search(r'addic r\d+, r\d+, .*"(_[^"]*)"', line)
    if m and last_off is not None:
        print(f'{a:08x} +{last_off:#06x} {m.group(1)}'); last_off = None
        continue
    m = re.search(r'addic r27, r4, .*"(\w[^"]*)"', line)
    if m and last_off is not None:
        print(f'{a:08x} +{last_off:#06x} {m.group(1)}'); last_off = None

