"""Build English replacements for GB2 localized tables.
Output: translations.json  { gb2_jp_hash: { row_index: { col: english } } } plus stats of what's left."""
import sys, re, json, collections
sys.path.insert(0, '.')
import align, dt2
SP = '.'
JP = re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]')
PLACEHOLDER = {'NA', '-', '', 'Not In Use', 'Unused'}

# tables whose IDs keep the same meaning between games
ID_TABLES = ['2C20F326', '2FD5C983', '31421E81', '315D2BB8', '5A49AF8B', 'EC2588F0', '85308A0B']
# all GB2 localized JP tables we patch (29 families; story script 4AF187AF excluded)
ALL_JP = align.PAIRS + ['09CA2AFB', '164C728A', '164D3867', '16677FC1', '2D37B8BE', '2D387E9B', '2D52C5F5',
                        '3142E45E', '6DC0B753', 'CB2D640E', 'DFA3CB28', 'FDEE63F4']

def load_phrases():
    try:
        return json.load(open(SP + r'\phrases.json', encoding='utf8'))
    except FileNotFoundError:
        return {}

def main():
    glossary = {}
    trans = {}
    for jp in ID_TABLES:
        en = f'{int(jp, 16) - 0xBB:08X}'
        a, b = align.table(jp), align.table(en)
        ib = {r[0]: r for r in b}
        for r in a:
            if r[0] not in ib: continue
            for c, v in enumerate(r):
                if isinstance(v, str) and JP.search(v) and c < len(ib[r[0]]):
                    e = ib[r[0]][c]
                    if isinstance(e, str) and e.strip() not in PLACEHOLDER and not JP.search(e):
                        glossary.setdefault(v, e)
    phrases = load_phrases()
    glossary.update(phrases.get('exact', {}))
    glossary.update(json.load(open(SP + r'\sysmsg.json', encoding='utf8')))
    glossary.update(json.load(open(SP + r'\sysmsg2.json', encoding='utf8')))
    terms = sorted(phrases.get('terms', {}).items(), key=lambda kv: -len(kv[0]))
    left = collections.Counter()
    done = total = 0
    for jp in ALL_JP:
        le, cols, rows, body = dt2.load(jp)
        t = {}
        for i, r in enumerate(rows):
            for c in range(len(r['fixed'])):
                try: v = align.cell(r, c, le)
                except Exception: continue
                if not (isinstance(v, str) and JP.search(v)): continue
                total += 1
                e = glossary.get(v)
                if e is None and terms:
                    s = v
                    for k, tv in terms:
                        s = s.replace(k, tv)
                    if not JP.search(s):
                        e = s
                if e is not None:
                    t.setdefault(i, {})[c] = e; done += 1
                else:
                    left[v] += 1
        trans[jp] = t
    json.dump(trans, open(SP + r'\translations.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    json.dump(glossary, open(SP + r'\glossary.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print(f'glossary {len(glossary)}; translated cells {done}/{total}')
    json.dump(left.most_common(), open(SP + r'\untranslated.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)

if __name__ == '__main__':
    main()

