"""modestack2.py <in elf (1.03, may already have the startup prompt)> <out elf>

Gundam Breaker 2 (BLAS50770 1.03) "mode overdrive": power modes (Hyper Trance: Trans-Am, NT-D, EXAM...) stack,
stacked modes add damage, and a strain meter overloads and stuns your Gundam. Code is placed in the zero padding
after segment 0 (vaddr 0xB9F968..0xBA0000), which this script makes part of segment 0 (filesz/memsz grown).

Unit fields (UnitMS, r = unit pointer):
  +0x1B90 mode timer (float, -1 = off)   +0x13C0 flags (0x100 mode on, 0x200 mode on last frame)
  +0x1B5C extra stacks (new, padding)    +0x1B54 strain 0..1 (new, padding)   +0x1B58 overloaded flag (new)
  +0x26E8 hit-stop time, +0x26EC hit-stop time scale (used here as the overload stun)
Hooks:
  0x0BAF54/0x0BAF70  skill starts a mode       -> SKILL (refuse while overloaded, stack, keep longer timer)
  0x0222C0/0x0AC778/0x0AC798/0x365E40 other starts -> OTHER (stacks = 0)
  0x3197E8 per-frame movement stat block       -> SPEED (mode multipliers applied once more per stack)
  0x316A48 per-frame mode timer update         -> STRAIN (fill / overload+stun / drain)
  0x3137E8/0x3139DC hit records copied in      -> DMG (damage x DMG_MUL per stack if the attacker is stacking)
"""
import sys, struct
from capstone import Cs, CS_ARCH_PPC, CS_MODE_64, CS_MODE_BIG_ENDIAN

# ---- tuning
DMG_MUL = 1.3        # damage multiplier per extra stacked mode (compounds)
FILL = 1.0 / 12.0    # strain per second per extra stacked mode (1 extra mode: full in 12 s)
DRAIN = 1.0 / 8.0    # strain drained per second when not stacking (full bar empties in 8 s)
STUN_TIME = 4.0      # seconds your Gundam is stunned on overload
STUN_SCALE = 0.05    # time scale while stunned (near frozen)
MAXSTACK = 3

src, dst = sys.argv[1], sys.argv[2]
d = bytearray(open(src, 'rb').read())
BASE = 0x10000
def rd(va): return struct.unpack('>I', d[va - BASE:va - BASE + 4])[0]
def wr(va, w): d[va - BASE:va - BASE + 4] = struct.pack('>I', w & 0xffffffff)

# ---- encoders
def D(op, a, b, imm): return (op << 26) | (a << 21) | (b << 16) | (imm & 0xffff)
lwz = lambda rt, off, ra: D(32, rt, ra, off)
stw = lambda rs, off, ra: D(36, rs, ra, off)
lfs = lambda ft, off, ra: D(48, ft, ra, off)
stfs = lambda fs, off, ra: D(52, fs, ra, off)
addi = lambda rt, ra, i: D(14, rt, ra, i)
li = lambda rt, i: D(14, rt, 0, i)
lis = lambda rt, i: D(15, rt, 0, i)
addic_ = lambda rt, ra, i: D(13, rt, ra, i)
subfic = lambda rt, ra, i: D(8, rt, ra, i)
andi_ = lambda ra, rs, i: D(28, rs, ra, i)
ori = lambda ra, rs, i: D(24, rs, ra, i)
mr = lambda ra, rs: ori(ra, rs, 0)
cmpwi = lambda ra, i: D(11, 0, ra, i)
cmplwi = lambda ra, i: D(10, 0, ra, i)
stdu = lambda rs, off, ra: (62 << 26) | (rs << 21) | (ra << 16) | (off & 0xfffc) | 1
std = lambda rs, off, ra: (62 << 26) | (rs << 21) | (ra << 16) | (off & 0xfffc)
ld = lambda rt, off, ra: (58 << 26) | (rt << 21) | (ra << 16) | (off & 0xfffc)
def X31(s, a, b, xo): return (31 << 26) | (s << 21) | (a << 16) | (b << 11) | (xo << 1)
subfe = lambda rt, ra, rb: X31(rt, ra, rb, 136)
and_ = lambda ra, rs, rb: X31(rs, ra, rb, 28)
cmpw = lambda ra, rb: X31(0, ra, rb, 0)
mflr = lambda rt: (31 << 26) | (rt << 21) | (8 << 16) | (0 << 11) | (339 << 1)
mtlr = lambda rs: (31 << 26) | (rs << 21) | (8 << 16) | (0 << 11) | (467 << 1)
fcmpu0 = lambda fa, fb: (63 << 26) | (fa << 16) | (fb << 11)
fsub = lambda ft, fa, fb: (63 << 26) | (ft << 21) | (fa << 16) | (fb << 11) | (20 << 1)
fsubs = lambda ft, fa, fb: (59 << 26) | (ft << 21) | (fa << 16) | (fb << 11) | (20 << 1)
fadds = lambda ft, fa, fb: (59 << 26) | (ft << 21) | (fa << 16) | (fb << 11) | (21 << 1)
fmuls = lambda ft, fa, fc: (59 << 26) | (ft << 21) | (fa << 16) | (fc << 6) | (25 << 1)
fmr = lambda ft, fb: (63 << 26) | (ft << 21) | (fb << 11) | (72 << 1)
fsel = lambda ft, fa, fc, fb: (63 << 26) | (ft << 21) | (fa << 16) | (fb << 11) | (fc << 6) | (23 << 1)
BLR = 0x4E800020
BEQLR = 0x4D820020
BNELR = 0x4C820020
BLELR = 0x4C810020
NOP = 0x60000000
def b(at, to, link=0): return (18 << 26) | ((to - at) & 0x3fffffc) | link
def bc(at, to, bo, bi): return (16 << 26) | (bo << 21) | (bi << 16) | ((to - at) & 0xfffc)
COND = {'blt': (12, 0), 'bgt': (12, 1), 'beq': (12, 2), 'bge': (4, 0), 'ble': (4, 1), 'bne': (4, 2)}

class Asm:
    def __init__(s, base): s.base = base; s.w = []; s.lab = {}; s.fix = []
    def here(s): return s.base + 4 * len(s.w)
    def L(s, name): s.lab[name] = s.here()
    def e(s, *ws): s.w.extend(ws)
    def br(s, kind, name):  # kind: b, bl, blt...
        s.fix.append((len(s.w), kind, name)); s.w.append(0)
    def resolve(s, ext={}):
        for i, kind, name in s.fix:
            at = s.base + 4 * i; to = s.lab.get(name, ext.get(name))
            if kind == 'b': s.w[i] = b(at, to)
            elif kind == 'bl': s.w[i] = b(at, to, 1)
            else: s.w[i] = bc(at, to, *COND[kind])

START = 0x32E94C
STK, STR, OVH = 0x1B5C, 0x1B54, 0x1B58
TIMER, FLAGS = 0x1B90, 0x13C0
HS_T, HS_S = 0x26E8, 0x26EC
HT_OPD = 0xBB4C60            # isHyperTrance getter descriptor (vtable slot 0x4D0 of mobile-suit units)

# ---- sanity checks (1.03 program, not yet patched)
expect = {0x32E974: 0x909F1B7C, 0x32E97C: 0xD03F1B90, 0x3197E8: 0x3FC00119, 0x316A48: lwz(4, FLAGS, 27),
          0x3137E8: lfs(1, 0, 6), 0x3139DC: lfs(1, 0, 6)}
for va in (0x0BAF54, 0x0BAF70, 0x0222C0, 0x0AC778, 0x0AC798, 0x365E40): expect[va] = b(va, START, 1)
for va, w in expect.items():
    assert rd(va) == w, f'unexpected code at {va:#x}: {rd(va):08x} (not the 1.03 EBOOT, or already patched)'

# ---- grow segment 0 over its zero padding
phoff, = struct.unpack('>Q', d[0x20:0x28])
t, f, off, va, pa, fs, ms = struct.unpack('>IIQQQQQ', d[phoff:phoff + 48])
assert (t, off, va, fs, ms) == (1, 0, 0x10000, 0xB8F968, 0xB8F968), 'segment 0 not as expected'
NEWSZ = 0xB90000
assert not any(d[fs:NEWSZ]), 'padding not empty'
d[phoff + 32:phoff + 48] = struct.pack('>QQ', NEWSZ, NEWSZ)
CAVE = 0x10000 + fs          # 0xB9F968
CAVE_END = 0x10000 + NEWSZ   # 0xBA0000

a = Asm(CAVE)
# DATA first so its address is known
a.L('DATA')
consts = {'Z': 0.0, 'MAX': 1.0, 'FILL': FILL, 'DRN': DRAIN, 'STUNT': STUN_TIME, 'STUNS': STUN_SCALE, 'DMGM': DMG_MUL}
coff = {}
for k, v in consts.items(): coff[k] = 4 * len(a.w); a.e(struct.unpack('>I', struct.pack('>f', v))[0])
DATA = a.lab['DATA']
ha = (DATA + 0x8000) >> 16; lo = DATA - (ha << 16)
def data_ptr(r): a.e(lis(r, ha), addi(r, r, lo))

# SKILL: r3 unit, f1 new time
a.L('SKILL')
a.e(lwz(8, OVH, 3), cmpwi(8, 1), BEQLR)             # overloaded: the mode does not start
a.e(lfs(0, TIMER, 3), lwz(8, STK, 3), fsub(2, 0, 0), fcmpu0(0, 2))
a.br('bgt', 'S_ACT')
a.e(li(8, 0)); a.br('b', 'S_ST')
a.L('S_ACT')
a.e(addi(8, 8, 1), cmplwi(8, MAXSTACK)); a.br('ble', 'S_CAP')
a.e(li(8, MAXSTACK))
a.L('S_CAP')
a.e(fsub(2, 0, 1), fsel(1, 2, 0, 1))                 # f1 = max(remaining, new)
a.L('S_ST')
a.e(stw(8, STK, 3)); a.br('b', 'START')
# OTHER
a.L('OTHER')
a.e(li(8, 0), stw(8, STK, 3)); a.br('b', 'START')

# SPEED: called from the stat block; caller regs r29 unit, r31 state index, f31; free r27 r30; mode bool at caller 0x88(r1)
FR = 0x70
a.L('SPEED')
a.e(mflr(0), std(0, 0x10, 1), stdu(1, -FR, 1))
a.e(mr(30, 31), lwz(27, STK, 29), lwz(0, 0x88 + FR, 1), andi_(27, 27, 3), subfic(0, 0, 0), subfe(0, 0, 0), and_(27, 27, 0))
a.L('SP_LOOP')
a.e(li(31, 1), cmpwi(27, 0)); a.br('bne', 'SP_BODY')
a.e(mr(31, 30))
a.L('SP_BODY')
for g, off, kind in [(0x46FE90, 0x1598, 'mul'), (0x4709F0, 0x159C, 'mul'), (0x470850, 0x15D4, 'mul'),
                     (0x4706B0, 0x15EC, 'mul'), (0x4701D0, 0x1640, 'add')]:
    a.e(mr(4, 31)); a.br('bl', f'G{g:x}')
    a.e(lfs(2, off, 29), fmuls(1, 2, 1) if kind == 'mul' else fadds(1, 2, 1), stfs(1, off, 29))
a.e(mr(4, 31)); a.br('bl', 'G470030')
a.e(fsub(2, 1, 31), fsel(31, 2, 1, 31), addic_(27, 27, -1)); a.br('bge', 'SP_LOOP')
a.e(addi(1, 1, FR), ld(0, 0x10, 1), mtlr(0), BLR)

# STRAIN: r27 unit; must end with r4 = flags; free r3 r5-r8 f0-f8 cr0
a.L('STRAIN')
data_ptr(3)
a.e(lfs(0, STR, 27), lfs(2, coff['Z'], 3), lfs(3, coff['MAX'], 3))
a.e(fsel(0, 0, 0, 2), fsub(4, 3, 0), fsel(0, 4, 0, 2))      # sanitize strain to 0..MAX
a.e(lis(5, 0x119), lwz(5, 0x910, 5), lfs(5, 0xA4, 5))        # f5 = frame time (s)
a.e(lwz(7, OVH, 27), cmpwi(7, 1)); a.br('beq', 'ST_DRAIN')
a.e(lfs(6, TIMER, 27), fcmpu0(6, 2)); a.br('ble', 'ST_DRAIN')
a.e(lwz(6, STK, 27), andi_(6, 6, 3)); a.br('beq', 'ST_DRAIN')
a.e(lfs(7, coff['FILL'], 3), fmuls(7, 7, 5))
a.L('ST_FILL')
a.e(fadds(0, 0, 7), addic_(6, 6, -1)); a.br('bne', 'ST_FILL')
a.e(fcmpu0(0, 3)); a.br('blt', 'ST_STORE')
a.e(fmr(0, 3), li(7, 1), stw(7, OVH, 27), li(7, 0), stw(7, STK, 27),
    lis(7, 0xBF80), stw(7, TIMER, 27),                          # end the mode(s)
    lfs(8, coff['STUNT'], 3), stfs(8, HS_T, 27), lfs(8, coff['STUNS'], 3), stfs(8, HS_S, 27))
a.br('b', 'ST_STORE')
a.L('ST_DRAIN')
a.e(lfs(7, coff['DRN'], 3), fmuls(7, 7, 5), fsubs(0, 0, 7), fsel(0, 0, 0, 2), fcmpu0(0, 2))
a.br('bgt', 'ST_STORE')
a.e(li(7, 0), stw(7, OVH, 27))
a.L('ST_STORE')
a.e(stfs(0, STR, 27), lwz(4, FLAGS, 27), BLR)

# DMG: r6 incoming hit record, returns f1 = damage; free r0 r9 r12 f0 f13 cr0
a.L('DMG')
a.e(lfs(1, 0, 6), lwz(9, 0x98, 6), cmpwi(9, 0), BEQLR)
a.e(lwz(12, 0, 9), lwz(12, 0x4D0, 12), lis(0, HT_OPD >> 16), ori(0, 0, HT_OPD & 0xffff), cmpw(12, 0), BNELR)
a.e(lfs(0, TIMER, 9), fsub(13, 0, 0), fcmpu0(0, 13), BLELR)
a.e(lwz(12, STK, 9), andi_(12, 12, 3), BEQLR)
a.e(lis(9, ha), lfs(0, lo + coff['DMGM'], 9))
a.L('DM_LOOP')
a.e(fmuls(1, 1, 0), addic_(12, 12, -1)); a.br('bne', 'DM_LOOP')
a.e(BLR)

a.resolve({'START': START, 'G46fe90': 0x46FE90, 'G4709f0': 0x4709F0, 'G470850': 0x470850,
           'G4706b0': 0x4706B0, 'G4701d0': 0x4701D0, 'G470030': 0x470030})
assert a.here() <= CAVE_END, hex(a.here())
for i, w in enumerate(a.w): wr(CAVE + 4 * i, w)
L = a.lab

# ---- hooks
for va in (0x0BAF54, 0x0BAF70): wr(va, b(va, L['SKILL'], 1))
for va in (0x0222C0, 0x0AC778, 0x0AC798, 0x365E40): wr(va, b(va, L['OTHER'], 1))
wr(0x3197E8, b(0x3197E8, L['SPEED'], 1)); wr(0x3197EC, b(0x3197EC, 0x319890))
for va in range(0x3197F0, 0x319890, 4): wr(va, NOP)
wr(0x316A48, b(0x316A48, L['STRAIN'], 1))
for va in (0x3137E8, 0x3139DC): wr(va, b(va, L['DMG'], 1))

open(dst, 'wb').write(d)
md = Cs(CS_ARCH_PPC, CS_MODE_64 | CS_MODE_BIG_ENDIAN)
print(f'cave {CAVE:#x}..{a.here():#x} ({len(a.w)} words); labels', {k: hex(v) for k, v in L.items()})
if '-v' in sys.argv:
    for ins in md.disasm(bytes(d[CAVE - BASE:a.here() - BASE]), CAVE):
        print(f'  {ins.address:08x}: {ins.mnemonic} {ins.op_str}')
