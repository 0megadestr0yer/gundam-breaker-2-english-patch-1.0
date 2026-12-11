"""ebootpatch.py <src elf> <dst elf> <patches.json>: replace null-terminated strings in place.
patches.json: [{"old": "...", "new": "..."}]. Room = original string + following zero padding (up to next 4-byte boundary
of non-zero data). Prints file offset and virtual address of each (for an RPCS3 patch.yml)."""
import sys, json, struct
src, dst, pj = sys.argv[1:4]
d = bytearray(open(src, 'rb').read())
assert d[:4] == b'\x7fELF'
phoff, = struct.unpack('>Q', d[0x20:0x28]); phentsize, phnum = struct.unpack('>HH', d[0x36:0x3a])
segs = []
for i in range(phnum):
    o = phoff + i * phentsize
    ptype, flags, off, vaddr, paddr, filesz = struct.unpack('>IIQQQQ', d[o:o+40])
    segs.append((off, vaddr, filesz))
def va(fo):
    for off, v, sz in segs:
        if off <= fo < off + sz: return v + fo - off
for p in json.load(open(pj, encoding='utf8')):
    old = p['old'].encode('utf8') + b'\0'
    i = d.find(old)
    assert i >= 0 and d.find(old, i + 1) < 0, ('not unique / not found', p['old'])
    j = i + len(old)
    while j < len(d) and d[j] == 0: j += 1
    room = j - i
    if j % 4: room -= 0  # padding run ends at next data; keep it
    new = p['new'].encode('utf8') + b'\0'
    if len(new) > room:
        print('TOO LONG', len(new), 'room', room, p['new']); continue
    d[i:i+room] = new + b'\0' * (room - len(new))
    print(f'file 0x{i:X} vaddr 0x{va(i):X} room {room} used {len(new)}: {p["new"]}')
open(dst, 'wb').write(d)
