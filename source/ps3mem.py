"""ps3mem.py: read-only access to the PS3 memory of a running RPCS3 (finds the guest base by EBOOT code bytes)."""
import ctypes, ctypes.wintypes as wt, struct, subprocess, sys
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
PROCESS_QUERY_INFORMATION, PROCESS_VM_READ = 0x400, 0x10
class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_uint64), ('AllocationBase', ctypes.c_uint64), ('AllocationProtect', wt.DWORD),
                ('__a', wt.DWORD), ('RegionSize', ctypes.c_uint64), ('State', wt.DWORD), ('Protect', wt.DWORD),
                ('Type', wt.DWORD), ('__b', wt.DWORD)]
k32.VirtualQueryEx.argtypes = [wt.HANDLE, ctypes.c_uint64, ctypes.POINTER(MBI), ctypes.c_size_t]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.OpenProcess.restype = wt.HANDLE

def pid_of(name='rpcs3.exe'):
    out = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {name}', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
    return int(out.split('","')[1]) if name in out else None

class PS3:
    def __init__(s, base=None):
        s.pid = pid_of(); assert s.pid, 'RPCS3 not running'
        s.h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, s.pid); assert s.h
        s.base = base if base is not None else s.find_base()
    def raw(s, addr, n):
        buf = ctypes.create_string_buffer(n); got = ctypes.c_size_t()
        ok = k32.ReadProcessMemory(s.h, addr, buf, n, ctypes.byref(got))
        return buf.raw[:got.value] if ok else None
    def find_base(s):
        # PS3 vaddr 0x32E974 holds 0x909F1B7C (stw r4,0x1b7c(r31)); try common bases first, then scan big reservations
        sig = struct.pack('>II', 0x909F1B7C, 0x60000000)
        cands = [0x300000000, 0x100000000, 0x200000000, 0x400000000]
        for b in cands:
            r = s.raw(b + 0x32E974, 4)
            if r == sig[:4]: return b
        a = 0; m = MBI()
        while k32.VirtualQueryEx(s.h, a, ctypes.byref(m), ctypes.sizeof(m)):
            if m.RegionSize >= 0x10000000 and m.AllocationBase == m.BaseAddress:
                r = s.raw(m.BaseAddress + 0x32E974, 4)
                if r == sig[:4]: return m.BaseAddress
            a = m.BaseAddress + m.RegionSize
            if a > 0x7fffffffffff: break
        raise RuntimeError('guest base not found (is the game running?)')
    def r32(s, a): v = s.raw(s.base + a, 4); return struct.unpack('>I', v)[0] if v else None
    def rf(s, a): v = s.raw(s.base + a, 4); return struct.unpack('>f', v)[0] if v else None
    def rb(s, a, n): return s.raw(s.base + a, n)

if __name__ == '__main__':
    p = PS3(); print('pid', p.pid, 'base', hex(p.base))
