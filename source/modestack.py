"""modestack.py <in elf> <out elf> : Gundam Breaker 2 (BLAS50770 1.03) power-mode ("Hyper Trance") stacking patch.

How the game works (1.03 EBOOT, addresses are PPU virtual addresses = file offset + 0x10000):
  0x32E94C StartHyperTrance(unit r3, color r4, r5, time f1, r7): sets unit+0x1B7C color, +0x1B90 timer,
           +0x1B98 id, flag 0x100 in +0x13C0. A second mode just overwrites the same timer: no stacking.
  0x0BAF54 / 0x0BAF70: the two calls made when a skill action (Trans-Am, NT-D, EXAM, ...) starts a mode.
  0x3197E8..0x31988C: per-frame movement stat block: 5 getters indexed by state (1 = mode, 0/3 = awakening,
           2/4 = both) multiply/add unit stats +0x1598 +0x159C +0x15D4 +0x15EC (+=) +0x1640, max into f31.

Patch:
  * cave 0xB18FB0 (zero padding after .rodata, inside the executable segment):
      SkillEntry: if a mode is already running, stacks = min(stacks+1, 3) and time = max(remaining, new);
                  else stacks = 0. Then jump to StartHyperTrance.
      OtherEntry: stacks = 0, jump to StartHyperTrance (used by the non-skill callers).
    stacks live in unit+0x1B5C (alignment padding between _inputAngle and _inputVecDirect; never referenced).
  * stat block rewritten as a loop: the mode multipliers (state 1) are applied once more per extra stack,
    then the original state's multipliers, only while a mode is active.
"""
import sys, struct
from capstone import Cs, CS_ARCH_PPC, CS_MODE_64, CS_MODE_BIG_ENDIAN

src, dst = sys.argv[1], sys.argv[2]
d = bytearray(open(src, 'rb').read())
BASE = 0x10000
def rd(va): return struct.unpack('>I', d[va - BASE:va - BASE + 4])[0]
def wr(va, w): d[va - BASE:va - BASE + 4] = struct.pack('>I', w & 0xffffffff)

# encoders
def D(op, a, b, imm): return (op << 26) | (a << 21) | (b << 16) | (imm & 0xffff)
lwz = lambda rt, off, ra: D(32, rt, ra, off)
stw = lambda rs, off, ra: D(36, rs, ra, off)
lfs = lambda ft, off, ra: D(48, ft, ra, off)
addi = lambda rt, ra, i: D(14, rt, ra, i)
li = lambda rt, i: D(14, rt, 0, i)
addic_ = lambda rt, ra, i: D(13, rt, ra, i)      # addic.
subfic = lambda rt, ra, i: D(8, rt, ra, i)
andi_ = lambda ra, rs, i: D(28, rs, ra, i)       # andi.
ori = lambda ra, rs, i: D(24, rs, ra, i)
mr = lambda ra, rs: ori(ra, rs, 0)
cmpwi = lambda ra, i: D(11, 0, ra, i)
cmplwi = lambda ra, i: D(10, 0, ra, i)
def X31(s, a, b, xo): return (31 << 26) | (s << 21) | (a << 16) | (b << 11) | (xo << 1)
subfe = lambda rt, ra, rb: X31(rt, ra, rb, 136)
and_ = lambda ra, rs, rb: X31(rs, ra, rb, 28)
fcmpu0 = lambda fa, fb: (63 << 26) | (fa << 16) | (fb << 11)
fsub = lambda ft, fa, fb: (63 << 26) | (ft << 21) | (fa << 16) | (fb << 11) | (20 << 1)
fsel = lambda ft, fa, fc, fb: (63 << 26) | (ft << 21) | (fa << 16) | (fb << 11) | (fc << 6) | (23 << 1)
def b(at, to, link=0): return (18 << 26) | ((to - at) & 0x3fffffc) | link
def bc(at, to, bo, bi): return (16 << 26) | (bo << 21) | (bi << 16) | ((to - at) & 0xfffc)
bgt = lambda at, to: bc(at, to, 12, 1)
ble = lambda at, to: bc(at, to, 4, 1)
bne = lambda at, to: bc(at, to, 4, 2)
bge = lambda at, to: bc(at, to, 4, 0)

START = 0x32E94C
STACK = 0x1B5C          # stack counter offset in the unit
TIMER = 0x1B90
MAXSTACK = 3            # extra modes on top of the first (4 modes total)

# --- sanity: this must be the 1.03 program we analysed
expect = {0x32E974: 0x909F1B7C, 0x32E97C: 0xD03F1B90, 0x0BAF54: b(0x0BAF54, START, 1),
          0x0BAF70: b(0x0BAF70, START, 1), 0x0222C0: b(0x0222C0, START, 1), 0x0AC778: b(0x0AC778, START, 1),
          0x0AC798: b(0x0AC798, START, 1), 0x365E40: b(0x365E40, START, 1), 0x3197E8: 0x3FC00119}
for va, w in expect.items():
    assert rd(va) == w, f'unexpected code at {va:#x}: {rd(va):08x} (not the 1.03 EBOOT, or already patched)'
CAVE = 0xB18FB0
assert all(rd(CAVE + 4 * i) == 0 for i in range(20)), 'cave not empty'

# --- cave
cave = []
def emit(w): cave.append(w)
at = lambda: CAVE + 4 * len(cave)
SKILL = at()
emit(lfs(0, TIMER, 3))                 # f0 = remaining time
emit(lwz(8, STACK, 3))                 # r8 = stacks
emit(fsub(2, 0, 0))                    # f2 = 0.0
emit(fcmpu0(0, 2))
active_br = at(); emit(0)              # bgt ACTIVE
emit(li(8, 0))                         # not active: stacks = 0
store_br = at(); emit(0)               # b STORE
ACTIVE = at()
emit(addi(8, 8, 1))
emit(cmplwi(8, MAXSTACK))
cap_br = at(); emit(0)                 # ble +8
emit(li(8, MAXSTACK))
emit(fsub(2, 0, 1))                    # f2 = remaining - new
emit(fsel(1, 2, 0, 1))                 # f1 = max(remaining, new)
STORE = at()
emit(stw(8, STACK, 3))
emit(b(at(), START))
OTHER = at()
emit(li(8, 0))
emit(stw(8, STACK, 3))
emit(b(at(), START))
cave[(active_br - CAVE) // 4] = bgt(active_br, ACTIVE)
cave[(store_br - CAVE) // 4] = b(store_br, STORE)
cave[(cap_br - CAVE) // 4] = ble(cap_br, cap_br + 8)
assert len(cave) <= 20
for i, w in enumerate(cave): wr(CAVE + 4 * i, w)

for va in (0x0BAF54, 0x0BAF70): wr(va, b(va, SKILL, 1))
for va in (0x0222C0, 0x0AC778, 0x0AC798, 0x365E40): wr(va, b(va, OTHER, 1))

# --- stat block 0x3197E8..0x31988C (42 words)
BLK, BLKEND = 0x3197E8, 0x319890
orig = [rd(BLK + 4 * i) for i in range(42)]
getters = [(0x46FE90, 0x1598, 'mul'), (0x4709F0, 0x159C, 'mul'), (0x470850, 0x15D4, 'mul'),
           (0x4706B0, 0x15EC, 'mul'), (0x4701D0, 0x1640, 'add')]
# original body words for the 5 stat updates: lfs f2,off(r29) ; fmuls/fadds f1,f2,f1 ; stfs f1,off(r29)
fmuls = (59 << 26) | (1 << 21) | (2 << 16) | (1 << 6) | (25 << 1)   # fmuls f1, f2, f1
fadds = (59 << 26) | (1 << 21) | (2 << 16) | (1 << 11) | (21 << 1)  # fadds f1, f2, f1
ops = {}
for g, off, kind in getters:
    seq = (lfs(2, off, 29), fmuls if kind == 'mul' else fadds, D(52, 1, 29, off))
    assert all(w in orig for w in seq), (hex(off), [hex(w) for w in seq])   # same instructions as the original
    ops[off] = seq
blk = []
def bemit(w): blk.append(w)
bat = lambda: BLK + 4 * len(blk)
bemit(mr(30, 31))                       # r30 = original state index
bemit(lwz(27, STACK, 29))               # r27 = stacks
bemit(lwz(0, 0x88, 1))                  # r0 = mode active (bool written by the isHyperTrance call)
bemit(andi_(27, 27, 3))
bemit(subfic(0, 0, 0))                  # CA = (r0 == 0)
bemit(subfe(0, 0, 0))                   # r0 = 0 if no mode else -1
bemit(and_(27, 27, 0))                  # no mode -> no extra stacks
LOOP = bat()
bemit(li(31, 1))                        # extra stack uses the plain mode multipliers
bemit(cmpwi(27, 0))
skip = bat(); bemit(0)
bemit(mr(31, 30))                       # last pass uses the real state
BODY = bat()
blk[(skip - BLK) // 4] = bne(skip, BODY)
for g, off, kind in getters:
    bemit(mr(4, 31)); bemit(b(bat(), g, 1))
    for w in ops[off]: bemit(w)
bemit(mr(4, 31)); bemit(b(bat(), 0x470030, 1))
bemit(fsub(2, 1, 31))                   # same as original: f31 = max(f31, f1)
bemit(fsel(31, 2, 1, 31))
bemit(addic_(27, 27, -1))
bemit(bge(bat(), LOOP))
assert len(blk) <= 42, len(blk)
while len(blk) < 42: bemit(0x60000000)  # nop
for i, w in enumerate(blk): wr(BLK + 4 * i, w)

open(dst, 'wb').write(d)

md = Cs(CS_ARCH_PPC, CS_MODE_64 | CS_MODE_BIG_ENDIAN)
for name, a, n in (('cave', CAVE, len(cave)), ('stat block', BLK, 42)):
    print('---', name)
    for ins in md.disasm(bytes(d[a - BASE:a - BASE + 4 * n]), a):
        print(f'  {ins.address:08x}: {ins.mnemonic} {ins.op_str}')
print('--- call sites')
for va in (0x0BAF54, 0x0BAF70, 0x0222C0, 0x0AC778, 0x0AC798, 0x365E40):
    ins = next(md.disasm(bytes(d[va - BASE:va - BASE + 4]), va)); print(f'  {va:08x}: {ins.mnemonic} {ins.op_str}')
