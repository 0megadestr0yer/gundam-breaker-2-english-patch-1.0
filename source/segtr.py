"""Translate button-prompt lines like '<D_PAD_ALL>選択　<OK>決定' segment by segment."""
import json, os, re
SP = os.path.dirname(os.path.abspath(__file__))
SEG = json.load(open(os.path.join(SP, 'segments.json'), encoding='utf8'))
SEG.update(json.load(open(os.path.join(SP, 'segments2.json'), encoding='utf8')))
PART = re.compile(r'^((?:<[A-Z0-9_]+>|[+/])+)(.*)$')

def seg_translate(s):
    if '<' not in s or '<br>' in s or '<c' in s:
        return None
    parts = [p for p in re.split('　+| {2,}', s) if p]
    out = []
    for p in parts:
        m = PART.match(p.strip())
        if not m:
            return None
        tags, word = m.group(1), m.group(2).strip()
        if not word:
            out.append(tags); continue
        if word not in SEG:
            return None
        out.append(f'{tags} {SEG[word]}')
    return '  '.join(out)
