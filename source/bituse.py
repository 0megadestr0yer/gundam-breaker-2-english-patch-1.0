"""bituse.py <fieldoff hex> <rlwinm mb> : find loads of field followed (within 6 lines) by rlwinm test of a bit."""
import sys, re
off = sys.argv[1]; bit = sys.argv[2]
lines = open(r'.\dis.txt', encoding='utf8').read().split('\n')
for i, l in enumerate(lines):
    m = re.search(r'lwz (r\d+), ' + off + r'\((r\d+)\)', l)
    if not m: continue
    r = m.group(1)
    for j in range(i + 1, min(i + 8, len(lines))):
        if re.search(rf'(rlwinm|andi\.) r\d+, {r}, ', lines[j]) and (f'{bit}, {bit}' in lines[j] or 'andi' in lines[j]):
            print(l[:10], '|', lines[j].strip()); break
