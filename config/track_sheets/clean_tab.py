#!/usr/bin/env python3
"""Make a cleaned copy of one track-sheet tab: one row per track, files checked on the tracks server,
ACCESS filled (blank -> PUBLIC, private -> COLLABORATOR), rows grouped by technique (gene models first).
usage: clean_tab.py <tab.tsv> <server_listing.txt> <Organism/assembly prefix on server> <out_prefix> [first_old_row]
first_old_row: rows from here on are an older copy of the list; there a row is dropped when its file is
already a kept track (above it, two rows may share a file on purpose: bar/line view, BAM + coverage).
writes <out_prefix>.tsv (paste into the tab) and <out_prefix>.dropped.tsv (rows left out, with reason)"""
import csv, sys, collections, re
tab, listing, srv, out = sys.argv[1:5]
first_old = int(sys.argv[5]) if len(sys.argv) > 5 else 10**9
P = 'https://tracks.stowers.org:8080/moop/data/tracks/'
files = {l.strip()[2:] for l in open(listing) if l.startswith('./')}
byname = collections.defaultdict(list)
for f in files:
    if f.startswith(srv + '/'):
        byname[f.split('/')[-1]].append(f)
rows = list(csv.reader(open(tab, newline=''), delimiter='\t'))
h = rows[0]; I = {c: i for i, c in enumerate(h)}
g = lambda r, c: (r[I[c]].strip() if c in I and I[c] < len(r) else '')
ONE_FILE_PER_TRACK = ('.bw', '.bigwig', '.bb', '.bigbed', '.bam', '.cram', '.maf', '.maf.gz', '.vcf.gz')
RANK = {'sequence': 0, 'nucleotide alignment': 1, 'protein alignment': 2, 'rnaseq': 3, 'chipseq': 4,
        'atacseq': 5, 'phast': 6, 'phylop': 6, 'whole genome alignment': 6, 'aligned reads': 7}
kept, dropped, seen_id, seen_path = [], [], {}, {}
has_blocks = any(r and r[0].lstrip().startswith('#') for r in rows[1:])
in_block = False
for n, r in enumerate(rows[1:], start=2):
    r = r + [''] * (len(h) - len(r))
    tid, name, path = g(r, 'TRACK_ID'), g(r, 'NAME'), g(r, 'TRACK_PATH')
    if not any(c.strip() for c in r):
        continue
    if r[0].lstrip().startswith('#'):
        # formatting / combo lines: "# heading", "## color: group", "### end" -- always kept, in place
        in_block = not r[0].lstrip().startswith('###')
        kept.append((0, len(kept), r)); continue
    if in_block and tid:
        # a track listed again inside a block is meant to be there (MOOP reads it as a reference)
        kept.append((0, len(kept), r)); continue
    if not tid:
        dropped.append([str(n), '', 'no TRACK_ID', ' | '.join(c for c in r if c.strip())[:80]]); continue
    if tid in seen_id:
        k = seen_id[tid]
        diff = [c for c in h if c != 'ACCESS' and g(r, c) and g(r, c) != g(k[1], c)]
        dropped.append([str(n), tid, f'same TRACK_ID as kept row {k[0]}', ('differs in: ' + ', '.join(diff)) if diff else 'identical']); continue
    if not path:
        fn = g(r, 'FILENAME')
        if ' ' in fn or ';' in fn:
            dropped.append([str(n), tid, 'no TRACK_PATH; FILENAME lists several files (old combined track)', fn[:80]]); continue
        hits = byname.get(fn.split('/')[-1], []) if fn else []
        if len(hits) == 1:
            path = P + hits[0]; r[I['TRACK_PATH']] = path
        else:
            dropped.append([str(n), tid, 'no TRACK_PATH and file not found on server' if not hits else 'no TRACK_PATH; several files match', fn[:80]]); continue
    elif path.startswith(P) and path[len(P):] not in files:
        dropped.append([str(n), tid, 'TRACK_PATH file not on server', path[len(P):]]); continue
    if n >= first_old and path.lower().endswith(ONE_FILE_PER_TRACK) and path in seen_path:
        dropped.append([str(n), tid, f'same file as kept row {seen_path[path]} ({seen_id_name[path]})', path.split('/')[-1]]); continue
    if not name:
        dropped.append([str(n), tid, 'no NAME', '']); continue
    a = g(r, 'ACCESS').upper()
    r[I['ACCESS']] = 'COLLABORATOR' if a in ('PRIVATE', 'COLLABORATOR') else (a if a in ('ADMIN', 'IP_IN_RANGE', 'PUBLIC') else 'PUBLIC')
    seen_id[tid] = (n, r); seen_path.setdefault(path, n)
    globals().setdefault('seen_id_name', {}).setdefault(path, tid)
    kept.append((RANK.get(g(r, 'technique').lower(), 8), len(kept), r))
if not has_blocks:
    kept.sort(key=lambda x: (x[0], x[1]))   # tabs with blocks keep their own order
w = csv.writer(open(out + '.tsv', 'w', newline=''), delimiter='\t', lineterminator='\n')
w.writerow(h); [w.writerow(r) for _, _, r in kept]
w = csv.writer(open(out + '.dropped.tsv', 'w', newline=''), delimiter='\t', lineterminator='\n')
w.writerow(['old_row', 'TRACK_ID', 'why left out', 'detail']); w.writerows(dropped)
c = collections.Counter(re.sub(r' \d+.*| \(.*', '', d[2]) for d in dropped)
print(f'kept {len(kept)} tracks; left out {len(dropped)} rows:', dict(c))
print('by technique:', dict(collections.Counter(g(r, 'technique') for _, _, r in kept)))
