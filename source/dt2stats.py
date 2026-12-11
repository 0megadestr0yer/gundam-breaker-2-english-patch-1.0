import sys, os, re, glob
pat = re.compile(rb'(?:[\xe3-\xe9][\x80-\xbf]{2}|\xef\xbc[\x80-\xbf]|[\x20-\x7e])*(?:[\xe3-\xe9][\x80-\xbf]{2})(?:[\xe3-\xe9][\x80-\xbf]{2}|\xef[\xbc\xbd][\x80-\xbf]|[\x20-\x7e])*')
tot_files = jp_files = 0
allstr = set()
per = []
for d in sys.argv[1:]:
    for f in glob.glob(os.path.join(d, '*.bin')):
        b = open(f, 'rb').read()[0x80:]
        tot_files += 1
        s = [m.group().decode('utf8', 'ignore') for m in pat.finditer(b)]
        s = [x for x in s if len(x) >= 2]
        if s:
            jp_files += 1
            allstr.update(s)
            per.append((len(s), os.path.basename(d), os.path.basename(f), s[:4]))
per.sort(reverse=True)
print('tables', tot_files, 'with_jp', jp_files, 'unique_jp_strings', len(allstr), 'chars', sum(len(x) for x in allstr))
for p in per[:25]:
    print(p)
