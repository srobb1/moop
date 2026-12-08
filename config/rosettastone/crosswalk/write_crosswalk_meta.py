#!/usr/bin/env python3
"""write_crosswalk_meta.py -- make a crosswalk.sqlite describe its own sources (meta 'sources').

Usage:
  write_crosswalk_meta.py CROSSWALK.sqlite [--organism-db organism.sqlite] [--sources sources.tsv]
                          [--probe SET ...] [--transcripts HUB=SOURCE ...] [--ambiguous-ids FILE.json]
                          [--backup] [--dry-run]

Writes, in place and in one transaction (web note CROSSWALK_SELF_DESCRIBING_FROM_WEB_2026-12-08.md):
  meta 'sources'        JSON object, one entry per source in map, alias or unlinked:
                          hub          true for a hub (a key of meta 'hubs')
                          ids          genes | transcripts | proteins | probes | other: what the ids ARE
                          assembly,    MOOP folder names when the source is a MOOP gene set (organism.sqlite;
                          gene_set     a name on several assemblies goes by <genome_accession>_<gene_set>,
                                       the same rule as scripts/lib.sh and check_crosswalk.py)
                          transcripts  for a hub: the source holding that hub's transcript ids
                          label        a default name for people (the site's admin can override it)
  meta 'ambiguous_ids'  the JSON file given with --ambiguous-ids, copied as is (Smed: Contig numbers that
                        mean different sequences in different sets, and which papers used which).
  meta 'source_count'   the number of sources; files built before 2026-12-08 kept it in 'sources', which
                        now holds the JSON, so an old numeric 'sources' is moved here.

ids, worked out (a 'ids' column in --sources overrides it):
  1. what organism.sqlite stores the source's ids as (feature_type gene -> genes, mRNA/transcript ->
     transcripts, protein -> proteins; majority of a sample, when at least half are found there);
  2. else: a --probe set -> probes; a hub's own source -> genes; <hub>_transcripts (or --transcripts
     HUB=SOURCE) and every other source -> transcripts (query sets are mapped by their transcripts).
label: the --sources file's label, else "<gene_set> gene models" / "<gene_set> transcript models" for a
MOOP gene set, else the source name.

--sources FILE: tab-separated  source  label  [ids]  ('#' lines and blank lines skipped). A source in the
file that is not in the crosswalk is reported and ignored.
Used by build_crosswalk.sh on every build; run by hand to add the rows to a file that was already built.
"""
import argparse
import json
import os
import shutil
import sqlite3
import sys

IDS = ("genes", "transcripts", "proteins", "probes", "other")


def read_sources(path):
    out = {}
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            f = line.split("\t")
            if f[0] == "source":                # header row
                continue
            if len(f) < 2:
                sys.exit(f"{path}:{n}: expected source<TAB>label[<TAB>ids]")
            ids = f[2].strip() if len(f) > 2 else ""
            if ids and ids not in IDS:
                sys.exit(f"{path}:{n}: ids '{ids}' is not one of {', '.join(IDS)}")
            out[f[0].strip()] = {"label": f[1].strip(), "ids": ids}
    return out


def moop_gene_sets(path):
    """crosswalk name -> (assembly folder, gene set folder), the naming rule of check_crosswalk.py"""
    if not path:
        return {}
    o = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    rows = o.execute("SELECT a.genome_accession, g.gene_set_name FROM gene_set g JOIN genome a USING (genome_id)").fetchall()
    count = {}
    for _, gs in rows:
        count[gs] = count.get(gs, 0) + 1
    return {(f"{asm}_{gs}" if count[gs] > 1 else gs): (asm, gs) for asm, gs in rows}


FEATURE_IDS = {"gene": "genes", "mrna": "transcripts", "transcript": "transcripts", "protein": "proteins"}


def stored_types(db, organism_db, names, tables, sample=2000):
    """source -> ids type from organism.sqlite feature_type, for sources whose ids MOOP holds"""
    if not organism_db:
        return {}
    db.execute("ATTACH ? AS o", (organism_db,))      # only read
    out = {}
    for name in names:
        ids = []
        for t in ("map", "unlinked"):
            if t in tables and len(ids) < sample:
                ids += [r[0] for r in db.execute(f"SELECT DISTINCT accession FROM {t} WHERE source = ? LIMIT ?",
                                                 (name, sample - len(ids)))]
        if not ids:
            continue
        counts = {}
        for i in range(0, len(ids), 500):
            chunk = ids[i:i + 500]
            q = ",".join("?" * len(chunk))
            for ft, c in db.execute(f"SELECT lower(feature_type), COUNT(DISTINCT feature_uniquename) FROM o.feature "
                                    f"WHERE feature_uniquename IN ({q}) GROUP BY 1", chunk):
                if ft in FEATURE_IDS:
                    counts[FEATURE_IDS[ft]] = counts.get(FEATURE_IDS[ft], 0) + c
        if counts:
            kind, c = max(counts.items(), key=lambda kv: kv[1])
            if c >= len(ids) / 2:
                out[name] = kind
    db.execute("DETACH o")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("crosswalk")
    ap.add_argument("--organism-db")
    ap.add_argument("--sources")
    ap.add_argument("--probe", action="append", default=[])
    ap.add_argument("--transcripts", action="append", default=[], metavar="HUB=SOURCE")
    ap.add_argument("--ambiguous-ids")
    ap.add_argument("--backup", action="store_true", help="keep a copy as CROSSWALK.before_meta_<date>")
    ap.add_argument("--dry-run", action="store_true", help="print what would be written, change nothing")
    a = ap.parse_args()

    db = sqlite3.connect(a.crosswalk)
    fmt = db.execute("SELECT value FROM meta WHERE key = 'format'").fetchone()
    if not fmt or fmt[0] not in ("crosswalk/1", "crosswalk/2"):
        sys.exit(f"{a.crosswalk}: meta format is {fmt[0] if fmt else 'missing'}, not crosswalk/1 or /2")
    hubs = json.loads(db.execute("SELECT value FROM meta WHERE key = 'hubs'").fetchone()[0])
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    names = set()
    for t in ("map", "alias", "unlinked"):
        if t in tables:
            names |= {r[0] for r in db.execute(f"SELECT DISTINCT source FROM {t}")}
    names |= set(hubs)

    given = read_sources(a.sources) if a.sources else {}
    gsets = moop_gene_sets(a.organism_db)
    tx_of = {}                                  # transcripts source -> its hub
    for kv in a.transcripts:
        hub, _, src = kv.partition("=")
        tx_of[src] = hub
    for hub in hubs:
        if f"{hub}_transcripts" in names:
            tx_of.setdefault(f"{hub}_transcripts", hub)

    stored = stored_types(db, a.organism_db, names, tables)
    out = {}
    for name in sorted(names, key=str.lower):
        e = {}
        if name in hubs:
            e["hub"] = True
        if name in stored:
            ids = stored[name]
        elif name in a.probe:
            ids = "probes"
        elif name in hubs:
            ids = "genes"
        else:
            ids = "transcripts"
        g = given.get(name, {})
        e["ids"] = g.get("ids") or ids
        base = tx_of[name] if name in tx_of else name
        if base in gsets:
            e["assembly"], e["gene_set"] = gsets[base]
        if name in hubs:
            t = [s for s, h in tx_of.items() if h == name and s in names]
            if t:
                e["transcripts"] = t[0]
        if g.get("label"):
            e["label"] = g["label"]
        elif "gene_set" in e:
            e["label"] = f"{e['gene_set']} {'gene' if e['ids'] == 'genes' else 'transcript'} models"
        else:
            e["label"] = name
        out[name] = e

    unknown = sorted(set(given) - names)
    rows = [("sources", json.dumps(out, ensure_ascii=False, separators=(",", ":")))]
    # before 12-08 the builder wrote meta 'sources' = the number of sources: that count moves to 'source_count'
    old = db.execute("SELECT value FROM meta WHERE key = 'sources'").fetchone()
    if old and old[0].strip().isdigit():
        rows.append(("source_count", old[0].strip()))
    if a.ambiguous_ids:
        with open(a.ambiguous_ids) as fh:
            amb = json.load(fh)
        rows.append(("ambiguous_ids", json.dumps(amb, ensure_ascii=False, separators=(",", ":"))))

    print(f"{'SOURCE':40} {'HUB':4} {'IDS':12} {'ASSEMBLY/GENE_SET':45} LABEL")
    for name, e in out.items():
        where = f"{e['assembly']}/{e['gene_set']}" if "gene_set" in e else "-"
        print(f"{name:40} {'yes' if e.get('hub') else '':4} {e['ids']:12} {where:45} {e['label']}")
    for s in unknown:
        print(f"NOTE   {a.sources} names {s}, which is not in this crosswalk (ignored)")
    missing = [n for n in out if n not in given] if a.sources else []
    if missing:
        print(f"NOTE   no label in {a.sources} for: {', '.join(missing)} (default label used)")
    if a.dry_run:
        print("dry run: nothing written")
        return 0

    if a.backup:
        import datetime
        bak = f"{a.crosswalk}.before_meta_{datetime.date.today():%Y%m%d}"
        if not os.path.exists(bak):
            shutil.copy2(a.crosswalk, bak)
            print(f"backup: {bak}")
    with db:
        db.executemany("INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)", rows)
    ok = db.execute("PRAGMA integrity_check").fetchone()[0]
    if ok != "ok":
        sys.exit(f"integrity check failed: {ok}")
    print(f"wrote meta {', '.join(k for k, _ in rows)} to {a.crosswalk}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
