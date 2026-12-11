"""ppuhash.py <elf>: RPCS3-style PPU executable hash (sha1 over each phdr's type/flags and, for LOAD with memsz,
vaddr/memsz/segment bytes), plus the build's other details."""
import sys, struct, hashlib
d = open(sys.argv[1], 'rb').read()
phoff, = struct.unpack('>Q', d[0x20:0x28]); phentsize, phnum = struct.unpack('>HH', d[0x36:0x3a])
h = hashlib.sha1()
for i in range(phnum):
    o = phoff + i * phentsize
    ptype, flags, off, vaddr, paddr, filesz, memsz = struct.unpack('>IIQQQQQ', d[o:o+48])
    h.update(struct.pack('>II', ptype, flags))
    if ptype == 1 and memsz:
        h.update(struct.pack('>QQ', vaddr, memsz))
        h.update(d[off:off+filesz])
    print(f'phdr {i}: type {ptype:#x} flags {flags:#x} off {off:#x} vaddr {vaddr:#x} filesz {filesz:#x} memsz {memsz:#x}')
print('PPU-' + h.hexdigest())
