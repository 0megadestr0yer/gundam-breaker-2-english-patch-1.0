"""Merge story_en_*.json onto story_jp.json, auto-compose combined <br><br> lines, write story_tr.json."""
import json, os
SP = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(SP, 'story_jp.json'), encoding='utf8'))
E = []
for i in range(1, 9):
    E += json.load(open(os.path.join(SP, f'story_en_{i}.json'), encoding='utf8'))
print('manual', len(E), 'of', len(J))
M = dict(zip(J, E))
extra = json.load(open(os.path.join(SP, 'story_extra.json'), encoding='utf8')) if os.path.exists(os.path.join(SP, 'story_extra.json')) else {}
M.update(extra)
miss = []
for j in J[len(E):]:
    if j in M: continue
    parts = j.split('<br><br>')
    out = []
    for p in parts:
        if p in M: out.append(M[p]); continue
        # try splitting further on single <br> groupings that match known lines
        sub = p.split('<br>'); got = None
        for k in range(1, len(sub)):
            a, b = '<br>'.join(sub[:k]), '<br>'.join(sub[k:])
            if a in M and b in M: got = M[a] + '<br>' + M[b]; break
        if got is None: out = None; break
        out.append(got)
    if out is None: miss.append(j)
    else: M[j] = '<br><br>'.join(out)
print('missing', len(miss))
for m in miss: print(repr(m))
json.dump({j: M[j] for j in J if j in M}, open(os.path.join(SP, 'story_tr.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
