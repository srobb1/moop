#!/usr/bin/env python3
"""alignments_to_track_gff3.py -- RosettaStone alignments as a JBrowse GFF3 track (step 06).

Usage:
  alignments_to_track_gff3.py --sam ALIGNMENTS.sam --set NAME > out.gff3     (step 02, minimap2)
  alignments_to_track_gff3.py --psl ALIGNMENTS.psl --set NAME > out.gff3     (step 02a, pblat probes)

One `match` per alignment with one `match_part` per aligned block (exon), so a genome browser
draws each transcript or probe as one feature with its introns:

  match       ID=<set>.<n>; Name=<sequence id>; Target=<id> <start> <end>; identity; coverage
  match_part  ID=<set>.<n>.<i>; Parent=<set>.<n>; Target=<id> <start> <end> <strand>

- SAM: primary alignments only (flags 4, 256, 2048 skipped), i.e. one per transcript. Blocks are
  split at N (intron) operations; deletions stay inside a block. The SAM holds the WHOLE transcript
  (step 02 clips only its own GFF to the CDS), so UTRs are shown.
- PSL: every hit pblat kept (step 02a: >= 95% identity), so a probe may have several.
- identity = matching bases / (aligned + inserted + deleted bases), in %; coverage = aligned
  query bases / query length, in %. Both are attributes only: nothing is filtered on them.
- Output is not sorted (step 06 sorts, bgzips and indexes it).
"""
import argparse
import re
import sys

CIGAR_RE = re.compile(r'(\d+)([MIDNSHP=X])')


def esc(s):
    """GFF3 column 9 escaping for values."""
    return (s.replace('%', '%25').replace(';', '%3B').replace('=', '%3D')
             .replace('&', '%26').replace(',', '%2C').replace('\t', '%09'))


def emit(out, seqid, strand, qname, qlen, blocks, identity, coverage, set_name, n):
    """blocks: [(ref_start0, ref_end0, q_start0, q_end0)] in genome order, query coords forward."""
    mid = f'{set_name}.{n}'
    start = min(b[0] for b in blocks) + 1
    end = max(b[1] for b in blocks)
    qs = min(b[2] for b in blocks) + 1
    qe = max(b[3] for b in blocks)
    name = esc(qname)
    out.write(f'{seqid}\tRosettaStone\tmatch\t{start}\t{end}\t{identity:.1f}\t{strand}\t.\t'
              f'ID={esc(mid)};Name={name};Target={name} {qs} {qe};'
              f'identity={identity:.1f};coverage={coverage:.1f};query_length={qlen}\n')
    for i, (rs, re_, q0, q1) in enumerate(blocks, 1):
        out.write(f'{seqid}\tRosettaStone\tmatch_part\t{rs + 1}\t{re_}\t.\t{strand}\t.\t'
                  f'ID={esc(mid)}.{i};Parent={esc(mid)};Target={name} {q0 + 1} {q1} +\n')


def from_sam(path, set_name, out):
    n = 0
    with open(path) as fh:
        for line in fh:
            if line.startswith('@'):
                continue
            f = line.rstrip('\n').split('\t')
            flag = int(f[1])
            if flag & (4 | 256 | 2048) or f[5] == '*':
                continue
            qname, seqid, pos, cigar = f[0], f[2], int(f[3]) - 1, f[5]
            ops = [(int(a), b) for a, b in CIGAR_RE.findall(cigar)]
            qlen = sum(a for a, b in ops if b in 'MIS=XH')
            nm = next((int(t[5:]) for t in f[11:] if t.startswith('NM:i:')), None)
            # walk the CIGAR on the read as given in the SAM (forward of the genome strand)
            blocks, r, q = [], pos, 0
            bs = bq = None
            m = ins = dele = 0
            for a, b in ops:
                if b in 'M=X':
                    if bs is None:
                        bs, bq = r, q
                    r += a; q += a; m += a
                elif b == 'D':
                    if bs is None:
                        bs, bq = r, q
                    r += a; dele += a
                elif b == 'N':
                    if bs is not None:
                        blocks.append([bs, r, bq, q])
                    bs = None
                    r += a
                elif b in 'IS' or b == 'H':
                    if b == 'I':
                        ins += a
                        if bs is None:
                            bs, bq = r, q
                    q += a
            if bs is not None:
                blocks.append([bs, r, bq, q])
            if not blocks:
                continue
            rev = bool(flag & 16)
            if rev:  # query coordinates on the original (forward) transcript
                for b in blocks:
                    b[2], b[3] = qlen - b[3], qlen - b[2]
            mism = (nm - ins - dele) if nm is not None else 0
            identity = 100.0 * (m - mism) / max(m + ins + dele, 1)
            coverage = 100.0 * (m + ins) / max(qlen, 1)
            n += 1
            emit(out, seqid, '-' if rev else '+', qname, qlen, [tuple(b) for b in blocks],
                 identity, coverage, set_name, n)
    return n


def from_psl(path, set_name, out):
    n = 0
    with open(path) as fh:
        for line in fh:
            f = line.rstrip('\n').split('\t')
            if len(f) < 21 or not f[0].isdigit():
                continue
            match, mis, rep = int(f[0]), int(f[1]), int(f[2])
            qins, tins = int(f[5]), int(f[7])
            strand, qname, qsize = f[8], f[9], int(f[10])
            qstart, qend, tname = int(f[11]), int(f[12]), f[13]
            sizes = [int(x) for x in f[18].rstrip(',').split(',')]
            qst = [int(x) for x in f[19].rstrip(',').split(',')]
            tst = [int(x) for x in f[20].rstrip(',').split(',')]
            blocks = []
            for size, q0, t0 in zip(sizes, qst, tst):
                if strand.startswith('-'):  # qStarts are on the reverse complement
                    q0 = qsize - (q0 + size)
                blocks.append((t0, t0 + size, q0, q0 + size))
            # merge blocks separated by a short target gap (indels) into one exon-like block
            merged = [list(blocks[0])]
            for b in blocks[1:]:
                if b[0] - merged[-1][1] <= 20:
                    merged[-1][1] = b[1]
                    merged[-1][2] = min(merged[-1][2], b[2]); merged[-1][3] = max(merged[-1][3], b[3])
                else:
                    merged.append(list(b))
            aligned = match + mis + rep
            identity = 100.0 * (match + rep) / max(aligned + qins + tins, 1)
            coverage = 100.0 * (qend - qstart) / max(qsize, 1)
            n += 1
            emit(out, tname, strand[0], qname, qsize, [tuple(b) for b in merged],
                 identity, coverage, set_name, n)
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--sam')
    g.add_argument('--psl')
    ap.add_argument('--set', required=True, help='set name: ID prefix of every feature')
    a = ap.parse_args()
    out = sys.stdout
    out.write('##gff-version 3\n')
    n = from_sam(a.sam, a.set, out) if a.sam else from_psl(a.psl, a.set, out)
    print(f'{a.set}: {n} alignments', file=sys.stderr)


if __name__ == '__main__':
    main()
