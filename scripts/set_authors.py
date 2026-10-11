"""Replace a paper's author list with names pasted from a journal page.

Usage: python3 scripts/set_authors.py _papers/<file>.md "Name1=*,Name2=#" < pasted.txt

Accepts markdown links ([Name](url)), bullet lists, or comma/"and"/"&"-separated text.
Names are normalised to "Firstname MI Lastname" (periods removed, initials joined).
Marks: * co-first, # co-corresponding; matched by surname (or full name).
"""
import re, sys, pathlib

def parse(text):
    names = re.findall(r'\[([^\]]+)\]\([^)]*\)', text)
    if not names:
        text = re.sub(r'\s+(and|&)\s+', ', ', text.replace('\n', ', '))
        names = [n.strip(' *-•\t') for n in text.split(',')]
    out = []
    for n in names:
        n = re.sub(r'[\s\d†‡§¶,]+$', '', n).strip()       # trailing affiliation numbers
        n = n.replace('.', ' ').replace('#', ' ').replace('*', ' ')   # journal footnote symbols
        n = re.sub(r'\s+', ' ', n).strip()
        # join runs of single-letter initials: "Kevin C L Cheng" -> "Kevin CL Cheng"
        merged = []
        for i, t in enumerate(n.split(' ')):
            if i > 1 and len(t) == 1 and t.isupper() and re.fullmatch(r'[A-Z]+', merged[-1]):
                merged[-1] += t
            else:
                merged.append(t)
        if n: out.append(' '.join(merged))
    return out

def main():
    path = pathlib.Path(sys.argv[1])
    marks = {}
    if len(sys.argv) > 2 and sys.argv[2]:
        for kv in sys.argv[2].split(','):
            k, v = kv.split('=')
            marks[k.strip()] = v.strip()
    names = parse(sys.stdin.read())
    final = []
    for n in names:
        mk = ''
        for k, v in marks.items():
            if n == k or n.split()[-1] == k:
                mk = v
        final.append(n + mk)
    s = path.read_text()
    s = re.sub(r'^authors: \[.*\]$', 'authors: [' + ', '.join('"' + a.replace('"', '\\"') + '"' for a in final) + ']', s, flags=re.M)
    s = re.sub(r'^authors_truncated:.*\n', '', s, flags=re.M)
    path.write_text(s)
    print(len(final), 'authors:', ', '.join(final[:6]), '...', ', '.join(final[-3:]))
    unmatched = [k for k in marks if not any(a.rstrip('*#') == k or a.rstrip('*#').split()[-1] == k for a in final)]
    if unmatched: print('WARNING: marks not matched:', unmatched)

if __name__ == '__main__':
    main()
