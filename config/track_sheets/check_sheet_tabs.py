#!/usr/bin/env python3
"""Check every tab of the track workbook the way MOOP's GoogleSheetsParser reads it, plus sheet hygiene.
usage: check_sheet_tabs.py <tabs.tsv> <tab_tsv_dir> <server_listing.txt> <out.tsv>
Reads tabs line by line (as the PHP parser does: explode on \\n, str_getcsv on tabs)."""
import csv, os, re, sys, collections
tabs_file, tab_dir, listing, out_file = sys.argv[1:5]
PREFIX = 'https://tracks.stowers.org:8080/moop/data/tracks/'
files = {l.strip()[2:] for l in open(listing) if l.startswith('./')}
LEVELS = {'PUBLIC', 'COLLABORATOR', 'IP_IN_RANGE', 'ADMIN'}
moop = '/n/sci/SCI-004223-SBGENOMES/dev/smr_dev/moop/build_and_load_db/v2/data'
norm = lambda c: re.sub(r'[\s-]+', '_', c.strip().lower())
issues = []
def add(tab, kind, detail, n=1):
    issues.append([tab, kind, str(n), detail])
for line in list(open(tabs_file))[1:]:
    order, gid, tab = line.rstrip('\n').split('\t')
    if tab == 'Table of Contents':
        continue
    raw = open(os.path.join(tab_dir, f'{int(order):02d}_{gid}.tsv'), encoding='utf-8', errors='replace').read()
    lines = raw.split('\n')
    header = [norm(h) for h in lines[0].lstrip('﻿').strip().split('\t')]
    # --- tab name
    if not re.fullmatch(r'[A-Z][a-z]+_[a-z]+_[A-Za-z0-9_.]+', tab) or re.search(r'needs|backup|_v\d', tab):
        add(tab, 'tab name', 'not Genus_species_<assembly>')
    org = '_'.join(tab.split('_')[:2]) if '_' in tab else tab
    if not os.path.isdir(os.path.join(moop, org.replace('-', '_'))):
        add(tab, 'organism not in MOOP', f'{org}: no MOOP data folder (tracks cannot load until it is)')
    missing = [c for c in ('track_id', 'name', 'track_path') if c not in header]
    if missing:
        add(tab, 'layout', 'missing required column(s): ' + ', '.join(missing) + ' -- tab cannot load')
        continue
    ix = {c: i for i, c in enumerate(header) if not c.startswith('#')}
    g = lambda vals, c: (vals[ix[c]].strip() if c in ix and ix[c] < len(vals) else '')
    defs = {}; access = collections.Counter(); tech = collections.Counter()
    skipped = []; nopath_server = []; lost = []; dup_diff = []; badlevel = collections.Counter()
    combo = None; group = None; combos = []; combo_names = {}; refs = []
    for n, ln in enumerate(lines[1:], start=2):
        s = ln.strip()
        if not s:
            continue
        if s.startswith('###'):
            if combo and combo['groups']: combos.append(combo)
            combo = None; group = None; continue
        m = re.match(r'^# ([^#].*)', s)
        if m:
            if combo and combo['groups']:
                add(tab, 'combo', f'line {n}: combo "{combo["name"]}" not closed with "### end" -- ignored')
            combo = {'name': m.group(1).strip(), 'groups': {}, 'line': n}; group = None; continue
        m = re.match(r'^## (\S+):\s*(.+)', s)
        if m:
            group = m.group(2).strip()
            if combo is not None: combo['groups'][group] = []
            continue
        if s.startswith('#'):
            continue
        vals = ln.rstrip('\r').split('\t')
        tid, name, path = g(vals, 'track_id'), g(vals, 'name'), g(vals, 'track_path')
        in_group = combo is not None and group is not None
        if in_group and tid and not name and not path:
            combo['groups'][group].append((tid, n)); continue
        if not (tid and name and path):
            if any(v.strip() for v in vals):
                what = [k for k, v in (('TRACK_ID', tid), ('NAME', name), ('TRACK_PATH', path)) if not v]
                skipped.append(f'line {n} ({tid or name or path[:50]}): no ' + '/'.join(what))
            continue
        row = {c: g(vals, c) for c in ix}
        if tid in defs:
            diff = [c for c in row if c not in ('organism', 'assembly') and row[c] != defs[tid][1].get(c, '')]
            if diff: dup_diff.append(f'line {n}: {tid} repeats line {defs[tid][0]} with different {", ".join(diff[:4])}')
        else:
            defs[tid] = (n, row)
            a = (row.get('access') or row.get('access_level') or '').upper()
            access[a or '(blank = admins only)'] += 1
            if a and a not in LEVELS: badlevel[a] += 1
            tech[row.get('technique', '')] += 1
            if path.startswith('[link removed]'): lost.append(f'line {n} {tid}')
            elif path.startswith(PREFIX):
                rel = re.sub(r'/{2,}', '/', path[len(PREFIX):])
                if rel not in files: nopath_server.append(f'line {n} {tid}: {rel}')
            elif not path.startswith('http'):
                nopath_server.append(f'line {n} {tid}: not a URL: {path[:60]}')
        if in_group: combo['groups'][group].append((tid, n))
    if combo and combo['groups']: combos.append(combo)
    for c in combos:
        cid = re.sub(r'[/\\:]', '_', c['name'].lower().replace(' ', '_').replace(',', ''))
        if cid in combo_names:
            add(tab, 'combo', f'line {c["line"]}: combo "{c["name"]}" has the same name as line {combo_names[cid]} -- ignored')
        combo_names.setdefault(cid, c['line'])
        for gname, mem in c['groups'].items():
            bad = [f'{t} (line {l})' for t, l in mem if t not in defs]
            if bad: add(tab, 'combo', f'combo "{c["name"]}" group "{gname}" refers to undefined TRACK_ID(s): ' + '; '.join(bad[:5]) + (' ...' if len(bad) > 5 else ''), len(bad))
            if not [t for t, l in mem if t in defs]:
                add(tab, 'combo', f'combo "{c["name"]}" group "{gname}" has no tracks -- combo not built')
    if not defs:
        add(tab, 'empty', 'no track would load (no row with TRACK_ID + NAME + TRACK_PATH)')
    if skipped: add(tab, 'rows ignored', '; '.join(skipped[:6]) + (' ...' if len(skipped) > 6 else ''), len(skipped))
    if nopath_server: add(tab, 'file not on server', '; '.join(nopath_server[:4]) + (' ...' if len(nopath_server) > 4 else ''), len(nopath_server))
    if lost: add(tab, 'path lost', ', '.join(lost[:4]), len(lost))
    if dup_diff: add(tab, 'duplicate TRACK_ID differs', '; '.join(dup_diff[:3]) + (' ...' if len(dup_diff) > 3 else ''), len(dup_diff))
    blank = access.get('(blank = admins only)', 0)
    if blank: add(tab, 'ACCESS blank', f'{blank} of {len(defs)} tracks have no ACCESS (only admins see them)', blank)
    if badlevel: add(tab, 'ACCESS invalid', ', '.join(f'{k} x{v}' for k, v in badlevel.items()), sum(badlevel.values()))
    spell = collections.defaultdict(list)
    for t in tech:
        if t: spell[re.sub(r'[^a-z]', '', t.lower())].append(t)
    for k, v in spell.items():
        if len(v) > 1: add(tab, 'technique spelling', ' vs '.join(f'"{x}" x{tech[x]}' for x in v))
    add(tab, '_tracks_loaded', str(len(defs)), len(defs))
with open(out_file, 'w') as o:
    o.write('tab\tissue\tcount\tdetail\n')
    for r in issues: o.write('\t'.join(r) + '\n')
