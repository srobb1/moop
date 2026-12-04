#!/usr/bin/env python3
"""Convert an old label/key track tab to the TRACK_ID layout MOOP reads.

usage: convert_old_layout.py <tab.tsv> <server_listing.txt> <out_prefix> <server folder> [<server folder> ...]

label -> TRACK_ID, key -> NAME, analyist -> analyst, filename -> FILENAME,
'private tracks' -> ACCESS (private -> COLLABORATOR, else PUBLIC); every other column keeps its name.
TRACK_PATH: the server file under one of the given folders whose path ends with FILENAME
(or, failing that, whose name equals FILENAME's base name) -- only when exactly one matches.
'#' lines are kept in place; Overlay rows are dropped. Rows whose file is not found are kept
(empty TRACK_PATH) and listed in <out_prefix>.report.tsv.
"""
import csv, sys, os, collections

tab, listing, out = sys.argv[1:4]
folders = [f.strip('/') for f in sys.argv[4:]]
URL = 'https://tracks.stowers.org:8080/moop/data/tracks/'
files = [l.strip()[2:] for l in open(listing) if l.startswith('./')]
files = [f for f in files if any(f.startswith(d + '/') for d in folders)
         and not f.endswith(('.tbi', '.bai', '.csi', '.crai'))]
by_base = collections.defaultdict(list)
for f in files:
    by_base[os.path.basename(f)].append(f)

rows = list(csv.reader(open(tab, newline=''), delimiter='\t'))
old = rows[0]
rename = {'label': 'TRACK_ID', 'key': 'NAME', 'analyist': 'analyst', 'filename': 'FILENAME',
          'private tracks': 'ACCESS'}
cols = []
for c in old:
    c2 = rename.get(c.strip(), c.strip())
    cols.append(c2)
keep = [i for i, c in enumerate(cols) if c]          # drop unnamed columns
head = [cols[i] for i in keep]
if 'ACCESS' not in head: head.append('ACCESS')
head.append('TRACK_PATH')
H = {c: i for i, c in enumerate(head)}

def find(fn):
    fn = fn.strip().split('=')[0].strip()   # 'X.bw=a.bw,b.bw' -> X.bw
    if not fn: return None, 'no filename'
    gz = [fn + '.gz'] if not fn.endswith('.gz') else []
    for cand in [fn] + gz:
        hit = [f for f in files if f.endswith('/' + cand)]
        if len(hit) == 1: return hit[0], ''
        if len(hit) > 1: return None, f'{len(hit)} files end with {cand}'
    for cand in [os.path.basename(fn)] + ([os.path.basename(fn) + '.gz'] if gz else []):
        hit = by_base.get(cand, [])
        if len(hit) == 1: return hit[0], 'matched by file name only'
        if len(hit) > 1: return None, f'{len(hit)} files named {cand}'
    return None, 'not on server'

out_rows, report = [head], [['row', 'TRACK_ID', 'FILENAME', 'TRACK_PATH', 'note']]
stats = collections.Counter()
for n, r in enumerate(rows[1:], 2):
    r = r + [''] * (len(old) - len(r))
    new = [r[i].strip() for i in keep] + ([''] if len(head) - 1 > len(keep) else []) + ['']
    new = new[:len(head)]
    tid = new[0]
    if not any(new):
        continue
    if tid.startswith('#'):
        out_rows.append([tid] + [''] * (len(head) - 1)); stats['# line'] += 1; continue
    tech = new[H['technique']] if 'technique' in H else ''
    if 'overlay' in tech.lower():
        report.append([n, tid, new[H['FILENAME']], '', 'Overlay row dropped']); stats['overlay dropped'] += 1; continue
    acc = new[H['ACCESS']].strip().lower()
    new[H['ACCESS']] = 'COLLABORATOR' if acc == 'private' else ('PUBLIC' if acc in ('', 'public') else new[H['ACCESS']].upper())
    path, note = find(new[H['FILENAME']])
    if path:
        new[H['TRACK_PATH']] = URL + path; stats['path found'] += 1
    else:
        stats['no path'] += 1
    if note or not path:
        report.append([n, tid, new[H['FILENAME']], path or '', note])
    out_rows.append(new)

w = lambda p, rr: csv.writer(open(p, 'w', newline=''), delimiter='\t', lineterminator='\n').writerows(rr)
w(out + '.tsv', out_rows); w(out + '.report.tsv', report)
csv.writer(open(out + '.csv', 'w', newline=''), quoting=csv.QUOTE_ALL).writerows(out_rows)
used = {r[H['TRACK_PATH']][len(URL):] for r in out_rows[1:] if r[H['TRACK_PATH']]}
print(dict(stats), '| server files in folders:', len(files), 'used:', len(used))
