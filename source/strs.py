import sys, re
d = open(sys.argv[1], 'rb').read()[0x80:]
lim = int(sys.argv[2]) if len(sys.argv) > 2 else 40
c = 0
for m in re.finditer(rb'[^\x00]{2,}', d):
    s = m.group()
    try:
        t = s.decode('utf8')
    except UnicodeDecodeError:
        continue
    if not any(ord(ch) > 0x2000 for ch in t) and not re.fullmatch(r'[\x20-\x7e]{3,}', t):
        continue
    print(f'{m.start():06X} {t!r}')
    c += 1
    if c >= lim: break
