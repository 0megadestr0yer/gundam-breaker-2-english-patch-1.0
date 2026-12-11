"""Disassemble GB2 EBOOT text into dis.txt with lis/addi string resolution."""
import sys, struct, re
from capstone import Cs, CS_ARCH_PPC, CS_MODE_64, CS_MODE_BIG_ENDIAN
d = open(r'EBOOT_103.elf', 'rb').read()
BASE = 0x10000
end = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0x9f0000
md = Cs(CS_ARCH_PPC, CS_MODE_64 | CS_MODE_BIG_ENDIAN)
md.skipdata = True
def cstr(va):
    fo = va - BASE
    if 0 <= fo < len(d):
        m = re.match(rb'[\x20-\x7e]{3,80}', d[fo:fo+80])
        if m and d[fo+len(m.group())] == 0: return m.group().decode()
out = open(sys.argv[2] if len(sys.argv) > 2 else 'dis.txt', 'w', encoding='utf8')
regs = {}
off = 0
while off < end:
    chunk = d[off:off+0x10000]
    for ins in md.disasm(chunk, BASE + off):
        if ins.address >= BASE + end: break
        line = f'{ins.address:08x}: {ins.mnemonic} {ins.op_str}'
        m = ins.mnemonic; ops = [x.strip() for x in ins.op_str.split(',')]
        try:
            if m == 'lis':
                v = int(ops[1], 0) & 0xffff
                regs[ops[0]] = (v << 16) - (0x100000000 if v & 0x8000 else 0)
            elif m in ('addi', 'ori', 'addic') and ops[1] in regs and len(ops) == 3:
                imm = int(ops[2], 0)
                a = (regs[ops[1]] + imm) & 0xffffffff if m != 'ori' else (regs[ops[1]] | imm) & 0xffffffff
                s = cstr(a)
                line += f'   ; ={a:#x}' + (f' "{s}"' if s else '')
                if ops[0] != ops[1]: regs[ops[0]] = a
            elif m in ('lwz', 'lfs', 'stw', 'lbz', 'lhz', 'stfs', 'ld', 'lfd') and '(' in ops[1]:
                mm = re.match(r'(-?\w+)\((r\d+)\)', ops[1])
                if mm and mm.group(2) in regs:
                    a = (regs[mm.group(2)] + int(mm.group(1), 0)) & 0xffffffff
                    extra = ''
                    if m == 'lfs' and 0 <= a - BASE < len(d): extra = ' f=%g' % struct.unpack('>f', d[a-BASE:a-BASE+4])[0]
                    line += f'   ; [{a:#x}]{extra}'
        except Exception:
            pass
        if m in ('bl', 'b', 'blr', 'bctr', 'bctrl') : regs = {} if m != 'bl' else regs
        out.write(line + '\n')
    off += 0x10000
print('done')
