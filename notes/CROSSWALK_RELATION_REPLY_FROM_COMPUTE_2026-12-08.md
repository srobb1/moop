# Crosswalk relations + whole-set files -- reply from compute, for web (2026-12-08)

Answers `CROSSWALK_RELATION_COLUMN_FROM_WEB_2026-12-08.md` and `ROSETTA_WHOLE_SET_FILES_FROM_WEB_2026-12-07.md`.
Status: PROPOSAL. Nothing is rebuilt yet. Section 3 fixes OK by Sofia (12-08).

## 1. We already know every relation -- the build flattens it
RosettaStone step 05 writes `aliases/aliases.txt` (alias, accession, source, rule). There, the accession is the id as
it appears in the source's own FASTA (the **primary spelling**); the alias is another name for it, made by a per-source
rule (`config/rosettastone/examples/schmidtea_mediterranea/alias_rules.sh`) or a published table (SMU, NCBI).
`build_crosswalk.sh` then writes each alias as one more `map` row with the same ref_id. That step is where the
relation is lost; no guessing from name patterns is needed to get it back.

## 2. Format: take your option B -- `map` holds primary ids only, plus an `alias` table
    map    (accession, accession_lc, source, ref_id, hub)       -- primary ids only (as now, minus alias rows)
    alias  (alias, alias_lc, accession, source, kind, rule)     -- kind = synonym | group
    meta.format = crosswalk/2

- **synonym**: the alias names exactly one primary id (be/bo/ka/to/uc `isotigN` etc., ox `OX_Smed_1.0.N`, NCBI no-version).
- **group**: the alias names several primary ids -- a locus/gene-level name, or a contig name over its probes.
  "part_of" is just a group read from the other side: `Contig1000_SE3` (alias) groups the probes
  `Contig1000_SE3__192`, ... (primary ids, which are what aligned). So two kinds cover all of it.
- `kind` is set by counting (one target = synonym, more = group), not by name pattern. `rule` keeps the step 05
  rule name for anyone who needs the detail.
- Lookup: an id typed by a visitor is resolved through `alias` first ("you typed dd_3_0_1 = dd_Smed_v4_3_0_1", or
  "dd_19032 is a locus: 9 transcripts"), then looked up in `map`. Counts and one-to-one columns use `map` only, so
  they are right by construction.

Counts per Smed rule (aliases.txt of the live build, 2026-11-19):

| rule | source | aliases | of which point at >1 id | kind |
|---|---|---|---|---|
| drop_transcriptome_name | be/bo/ka/to/uc | 22-47k each | 0 | synonym |
| rename | ox_Smed_v2 | 21,411 | 0 | synonym |
| no_version, no_t3, ncbi_prot* | smed_ncbi_20240424 | 83k + 1k + 3k | 0 | synonym |
| est_names | smed_ncbi_20240424 | 81,931 | 8 | mostly synonym |
| truncate (`dd_N`) | dd_Smed_v4 | 26,401 | 4,830 | group (locus) |
| truncate | dd_Smed_v6 | 28,742 | 5,092 | group (locus) |
| rename (`tr5_N`) | mu_Smed_v1 | 14,703 | 3,565 | group (locus) |
| SMU | dd_Smed_v4 | 17,864 | 4,475 | mixed: old names, ~1/4 cover several contigs |
| truncate | GPL10652 / GPL15192 / GPL14150 | 16.8k / 5.9k / 37.9k | 16.7k / 5.8k / 495 | group (contig over probes) |
| rename | GPL14150_gene_models | 37,938 | 3,649 | group |

## 3. Your three unclear cases -- and a bug they led to
- **mu_Smed_v1 `tr5_N`**: a locus name. 3,565 of 14,703 cover more than one mu contig -> group.
- **dd_Smed_v4 `dd_N`**: a locus name. dd_Smed_v4 ids are `dd_Smed_v4_<locus>_<x>_<transcript>`; `dd_N` drops
  `_x_y`, so it covers every transcript of locus N -> group.
- **22,325 full vs 15,756 short**: every full id has a short form; several transcripts share one locus name.
- **SMU…**: names from the published SMU -> dd_v4 table. Mostly one contig; 4,475 cover several -> per-alias kind.

**A dd locus is not one gene.** Checked 2026-12-08 on 12 loci (blastn within each locus, and which S3h1 gene each
transcript reaches in the live crosswalk):
- Locus 20239, 31144, 8914: transcripts 100% identical where they overlap -> true isoforms of one gene.
- Locus **19032**: 9 transcripts on **4 different S3h1 genes** (h1SMcG0009428, 0009365/66, 0009422, 0009407);
  identity between those groups 85-88% -> paralogs assembled into one locus.
- Locus **11259**: 19 transcripts on 4 adjacent genes (h1SMcG0021998-0022001), 85-94% between groups -> a tandem family.
- Whole set: of 2,844 loci with 2+ transcripts on an h1 gene, **278 (10%)** have transcripts on separate h1 genes
  (no gene shared). So `dd_N` must show as a locus group ("9 transcripts on 4 genes"), never as one gene.

**Bug (rule `ddv4_rename`)**: it was meant for papers citing `dd_N_0_1` where the FASTA name differs, but it
turns *every* `dd_Smed_v4_N_x_y` into `dd_N_0_1`. So `dd_19032_0_1` currently also reaches the other 3 genes of
locus 19032. Across the set, **266 loci** have a transcript that shares no gene with `_0_1` and is still reached
through `dd_N_0_1`.
Fix (Sofia OK 12-08): `dd_N_0_1` -> `dd_Smed_v4_N_0_1` only. For the 776 loci that have no `_0_1`
transcript: 474 have a single transcript, so `dd_N_0_1` -> that one (unambiguous); the other 302 get no `dd_N_0_1`
alias (an id that would hit several transcripts of a mixed locus is worse than no match).

**Every other grouping alias, same check** (aliases naming 2+ ids; "separate genes" = the ids fall into groups that
share no S3h1 gene; live crosswalk, 2026-12-08):

| alias | source | aliases with 2+ ids on h1 | on separate genes | what it is |
|---|---|---|---|---|
| `dd_N` (truncate) | dd_Smed_v4 | 2,844 | 278 (10%) | locus name -> group |
| `dd_N_0_1` (ddv4_rename) | dd_Smed_v4 | 2,844 | 278 (10%) | meant as ONE transcript -> **bug, fixed above** |
| `dd_Smed_v6_N_0` (truncate) | dd_Smed_v6 | 2,744 | 219 (8%) | locus name (PlanMine form) -> group |
| `tr5_N` (rename) | mu_Smed_v1 | 1,704 | 162 (10%) | locus name; e.g. tr5_1030 = 10 transcripts on 4 genes -> group |
| `SMU…` | dd_Smed_v4 | 3,509 | 334 (10%) | published SMU table itself lists several contigs (SMU15000562 = 3457_0_1 + 3457_0_4, two genes) -> group, kept as published |
| `SMED_N_V2` (rename) | GPL14150_gene_models | 416 | 37 (9%) | gene-model name over its `_1` / `_1r` models -> group |
| probe contig names (truncate) | GPL10652 / GPL15192 / GPL14150 | 14,303 / 4,360 / 347 | 45 / 4 / 4 (<1%) | contig over its probes -> group |

So `dd_N_0_1` is the only rule that claims a single transcript but acts as a locus. The rest are locus- or
contig-level by design: correct as groups, and 8-10% of the locus names span more than one gene. Web: show a group
as "locus dd_19032: 9 transcripts on 4 genes", not as a translation to one gene.

**Second bug (dd_Smed_v6 short names are dead on the site)**: in MOOP the dd_v6 transcriptome is gene set `ddv6`, so
the crosswalk source is `ddv6`, but the alias rule labels its 41,745 aliases `dd_Smed_v6`. None of them reached
crosswalk.sqlite (`dd_Smed_v6_1000_0` finds nothing today; `dd_Smed_v6_1000_0_1` works). Fix: rename the alias
source to the MOOP gene set name (`ALIAS_SOURCE_RENAME="... dd_Smed_v6=ddv6"`) and have the build fail when an alias
source matches no crosswalk source. (Also 6 NCBI protein alias lines carry the rule name in the source column; same check catches them.)

## 4. Whole-set files (12-07 note)
- File name `<gene_set>.rosetta_stone.tsv` in the hub's gene-set folder: OK. Columns as you proposed.
- "Primary spelling only": yes, possible -- it is the `map` accession of crosswalk/2 (the FASTA id). Alias forms
  go in no file column; a `# ` header line will say aliases are searchable on the site.
- Locus/group names (`dd_N`, probes' contig names) are not rows; probes are rows (they are what aligned).
- Leave the Smed one-off in place until our file replaces it; we will say when.

## 5. Also new from compute (2026-12-08): hub/source names when a gene set name repeats
A gene set name found on more than one assembly of an organism is named `<genome_accession>_<gene_set>` in the
crosswalk (first case: Entosphenus tridentatus, HELIXER_2026 and MAKER_2020 on both GCA_014621495.2 and
GCA_014656915.2). Unique names are unchanged, so no live crosswalk changes. The site config `crosswalk` entry for
Entosphenus must list the 4 names, each with its own `gene_set` + `assembly`. If your code anywhere assumes
hub name == gene set name, please say.

## When
Order: compute changes alias rules + `build_crosswalk.sh` (crosswalk/2) + whole-set files ->
rebuild all crosswalks (Smed is the big one) -> ship with copy2moop. Web: please accept both crosswalk/1 and /2 until
every organism is rebuilt. Vocabulary (`synonym` / `group`) OK with you?
