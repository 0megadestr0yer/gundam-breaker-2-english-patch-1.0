"""Auto-translate Gunpla kit lines (CB2D640E) using the part-name/series glossary; writes kits_en.json, prints failures."""
import json, re, os
SP = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(SP, 'glossary.json'), encoding='utf8'))
M = json.load(open(os.path.join(SP, 'missing.json'), encoding='utf8'))
EXTRA = json.load(open(os.path.join(SP, 'kitnames.json'), encoding='utf8')) if os.path.exists(os.path.join(SP, 'kitnames.json')) else {}
NOTE = {'※HG仕様化されたガンダムブレイカー2限定品': '*Gundam Breaker 2 exclusive HG version',
        '※MG仕様化されたガンダムブレイカー2限定品': '*Gundam Breaker 2 exclusive MG version',
        '※フライングアーマー非同梱': '*Flying Armor not included'}
JP = re.compile(r'[぀-ヿ㐀-鿿ｦ-ﾟ]')

def name(n):
    n = n.strip().replace('　', ' ')
    for k in (n, n.replace(' ', ''), n.replace('・', '')):
        if k in EXTRA: return EXTRA[k]
        if k in G and not JP.search(G[k]): return G[k]
    return None

out, fail = {}, []
for s, e in M.items():
    if 'CB2D640E' not in e['fams']: continue
    parts = s.split('<br>')
    res, ok = [], True
    for p in parts:
        m = re.fullmatch(r'<c71>(.*)</c>', p)
        if m:
            t = name(m.group(1)) if JP.search(m.group(1)) else m.group(1)
            if t is None: ok = False; fail.append(m.group(1)); break
            res.append(f'<c71>{t}</c>'); continue
        if p in NOTE: res.append(NOTE[p]); continue
        if p == '未使用': res.append('Unused'); continue
        m = re.fullmatch(r'((?:HG|MG) 1/1(?:44|00))[ 　]*(.*)', p)
        pre, body = (m.group(1), m.group(2)) if m else ('', p)
        if not body.strip(): res.append(pre); continue
        t = name(body)
        if t is None:
            sp = re.fullmatch(r'(.*?)\s*[（(](.*)[)）]\s*', body)
            if sp and name(sp.group(1)) and name(sp.group(2)):
                t = f'{name(sp.group(1))} ({name(sp.group(2))})'
        if t is None: ok = False; fail.append(body.strip()); break
        res.append((pre + ' ' + t).strip())
    if ok: out[s] = '<br>'.join(res)
json.dump(out, open(os.path.join(SP, 'kits_en.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('kits ok', len(out)); print('fail unique', len(set(fail)))
for f in sorted(set(fail)): print(f)
