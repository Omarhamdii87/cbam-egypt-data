import csv, re, sys
from collections import Counter
from lxml import etree

SRC = sys.argv[1]   # the XHTML of Implementing Regulation (EU) 2025/2620 from the Publications Office
OUT = sys.argv[2]   # output CSV
NOTES = sys.argv[2] + '.notes.txt'

doc = etree.parse(SRC, etree.HTMLParser())

def norm(s):
    return re.sub(r'\s*\n\s*', ' ', s).strip()

def cell_text(td):
    ps = td.xpath('.//p')
    if ps:
        parts = [norm(''.join(p.itertext())) for p in ps]
        parts = [p for p in parts if p]
    else:
        t = norm(''.join(td.itertext()))
        parts = [t] if t else []
    return ' ; '.join(parts)

# locate the benchmark table: the leaf table whose first row starts with 'CN code' and 'Column A'
target = None
for tb in doc.xpath('//table'):
    if tb.xpath('.//table'):
        continue
    rows = tb.xpath('./tr|./tbody/tr')
    if rows and 'Column A' in ''.join(rows[0].itertext()) and norm(''.join(rows[0].xpath('./td|./th')[0].itertext())) == 'CN code':
        target = tb
        break
assert target is not None
rows = target.xpath('./tr|./tbody/tr')

data, sections, odd = [], [], []
hdr_rows = 0
for i, r in enumerate(rows):
    cells = r.xpath('./td|./th')
    texts = [cell_text(c) for c in cells]
    if i == 0:
        head = texts
        continue
    if texts and texts[0] == 'CN code':
        hdr_rows += 1
        odd.append(('repeated header', i, texts))
        continue
    digits = re.sub(r'\D', '', texts[0]) if texts else ''
    if not digits:
        sections.append((i, texts))
        continue
    if len(texts) != 4:
        odd.append(('cells!=4', i, texts))
    ca = texts[2] if len(texts) > 2 else ''
    cb = texts[3] if len(texts) > 3 else ''
    data.append([len(data) + 1, texts[0], digits, texts[1] if len(texts) > 1 else '', len(texts), ca, cb, ' | '.join(texts)])

with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['row_no', 'code_raw', 'code_digits', 'description', 'n_cells', 'col_a_raw', 'col_b_raw', 'cells_raw'])
    w.writerows(data)

# notes: all text from the 5.1 heading to the end of the document, outside the benchmark table
start = None
for p in doc.xpath('//p'):
    if norm(''.join(p.itertext())).startswith('5.1.'):
        start = p
        break
assert start is not None
started = False
emitted = set()
lines = ['COLUMN HEADS (as printed in table header row, with embedded line breaks collapsed): ' + ' | '.join(head), '']
for el in doc.iter('p'):
    if el is start:
        started = True
    if not started:
        continue
    if target in el.iterancestors():
        continue
    tr = next(el.iterancestors('tr'), None)
    if tr is None:
        t = norm(''.join(el.itertext()))
        if t: lines.append(t)
    elif tr.xpath('.//table'):
        t = norm(''.join(el.itertext()))
        if t:
            lines.append(t)
    else:
        if tr in emitted: continue
        emitted.add(tr)
        t = ' '.join(x for x in (cell_text(c) for c in tr.xpath('./td|./th')) if x)
        if t: lines.append(t)
open(NOTES, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

print('data rows:', len(data), '| section rows:', len(sections), '| repeated headers:', hdr_rows)
print('cell-count distribution:', dict(Counter(d[4] for d in data)))
print('rows with >1 value in Column B:', sum(1 for d in data if ' ; ' in d[6]))
print('rows with >1 value in Column A:', sum(1 for d in data if ' ; ' in d[5]))
print('empty A:', sum(1 for d in data if not d[5]), 'empty B:', sum(1 for d in data if not d[6]))
ind = Counter()
for d in data:
    for c in (d[5], d[6]):
        for m in re.findall(r'\(([0-9A-Z])\)', c): ind[m] += 1
print('indicators in cells:', dict(sorted(ind.items())))
print('section rows:', [s[1][0] for s in sections])
print('odd:', odd)
print('tables-with-rows under 5.3: 1 leaf benchmark table')
print('FIRST:', data[0][7]); print('LAST:', data[-1][7])
