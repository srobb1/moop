# Non-coding genes (lncRNA, pseudogenes, tRNA, rRNA ...) — notes, 2026-12-09

**Status: PARKED.** Sofia, 2026-12-09: "noncoding sequences are something we need to handle, but we can
put it off for now." Supersedes the 2026-10-21 position ("non coding is in jbrowse only, maybe a future
update"): handling them is now wanted, just not yet.

## Where things stand

- Non-coding genes are in each gene set's `genes.gff` -> genome browser track + its name search, and in the
  web-built `feature_coords.tsv` (with locations, e.g. `gene-LOC125573688`).
- They are NOT in `organism.sqlite`: no gene page, no site search, no Data Exporter / MOOPmart, no
  sequence download, no BLAST, no Rosetta Stone.
- Visitors do search for them. Of 101 site-search misses 2026-11-23 .. 12-09, both LOC names searched were
  non-coding: `LOC125573688` (Nvec RS_101, lncRNA; also searched as bare GeneID `125573688`, 4x) and
  `LOC114958762` (Acropora millepora RS_101, transcribed pseudogene).

## How many (gene rows by `gene_biotype`)

| biotype | Lamprey RS_2025_08 | Nvec RS_101 |
|---|---|---|
| protein_coding (loaded today) | 22,381 | 19,231 |
| lncRNA | 4,535 | 3,258 |
| pseudogene (+ transcribed) | 4,756 | 762 |
| tRNA | 2,881 | 9,571 |
| rRNA | 10,040 | 4,063 |
| snRNA / snoRNA / misc_RNA | 830 | ~1,870 |

Loading all of them roughly doubles the gene count; most of the extra rows are tRNA/rRNA copies, largely
from repeat arrays.

## Options

1. **Search fallback (web only, ~half a day).** On a zero-result search, look the term up in the gene set's
   `feature_coords.tsv`; answer "LOC… is a non-coding gene (lncRNA) on <seqid>:<start>-<end>, not in the
   gene pages" + a genome-browser link. Runs only on zero results (like the Rosetta hint). Biotype would
   need to be available (feature_coords.tsv has no biotype column today — read it from the GFF at build
   time, or add a column when the coords file is regenerated).
2. **Load lncRNA + pseudogenes into organism.sqlite (compute + web, days each).**
   - Compute: loader adds non-coding gene + transcript features with biotype, no CDS/protein; transcript
     sequences from NCBI `rna.fna` (XR_/NR_).
   - **IDs first:** NCBI gives them `gene-LOC…` IDs while coding genes are bare GeneIDs — settle with the
     GFF/FASTA ID alignment plan before loading.
   - Web: gene page must hide protein/domain/ortholog sections cleanly; a biotype label on gene pages and
     results; **counts stay split** (protein-coding vs non-coding) so gene-set stats and BUSCO comparisons
     are not muddled; transcript BLAST databases include ncRNA.
3. **All biotypes incl. tRNA/rRNA.** Option 2 + ~14–15k mostly-repeat rows per organism. Not recommended
   unless someone asks; the genome browser already shows them.

**Recommendation when picked up:** option 1 first (fixes the misses actually seen, no compute work), then
option 2 for lncRNA + pseudogenes together with the ID clean-up.

## Related

- Rosetta Stone GFF-alias rule (LOC/XP/versionless names) — skip non-coding genes there: they are not in
  `map`. Search-miss evidence 12-09 says other alias rules matter more (NV2.<n> shorthand, NVEC200_ IDs,
  PMZ_ without -RA, SMESG IDs).
