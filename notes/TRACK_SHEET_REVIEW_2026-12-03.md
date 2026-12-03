# Track sheet review: RNA-seq for expression bundles (2026-12-03)

Sofia's workbook `1RmSAkjrtZTw6VhpKJBH0HfG5F4VMtPEzXUSOhJLiPBM`, downloaded 2026-12-03 17:48 as xlsx:
`dev/smr_dev/expression_v2/sheets/workbook_2026-12-03.xlsx`, one TSV per tab in `workbook_2026-12-03_tsv/`,
counts in `workbook_2026-12-03_summary.txt`. Read only; nothing in the sheet was changed. Follows
notes/EXPRESSION_ALL_SHEETS_PLAN_2026-12-03.md. Not yet checked: whether BAMs exist (sheets list bigwigs).

## Summary

71 tabs, one per genome assembly (plus a Table of Contents). **RNA-seq that could become expression bundles is in
9 organisms**; the ~45 bat tabs and most others have only Sequence tracks (genome, gene models, evidence).

The most important finding: **several tabs' RNA-seq is aligned to a different assembly from the one MOOP uses**,
so those need realigning (the compbio bigwigs/BAMs can't be counted against MOOP's genes).

| Organism | Tab (assembly) | RNA-seq tracks | MOOP gene set | Can use existing alignments? |
|---|---|---|---|---|
| Nematostella vectensis | GCA_033964005.1 | 1,364 | NV2 (same) | **Done**: 17 bundles live |
| Petromyzon marinus | GCF_010993605.1 | 141 NCBI FPM + 25 piRNA | GCF_010993605.1 / PM2023 (same) | Probably; see lamprey note |
| Congeria kusceri | GCA_027627225.1 | 30 (15 SRX, tissues) | GCA_027627225.1 / COKUS1KC (same) | Probably |
| Nothobranchius furzeri | GCA_0433 tab (= GCA_043380555.1) | 60 (Riley Galton development) | GCF_043380555.1 / RS_2024_12 (same sequence as GCA, check) | Probably |
| Nothobranchius furzeri | GCF_001465895.1 + RefSeq10 tabs | 312 / 126 (WEW regeneration, aging; Brunet diapause; brain) | not this assembly | **Realign** to GCF_043380555.1 |
| Montipora capitata | Mcap_2019 | 239 (3 experiments) | HIv3 | **Realign** |
| Chamaeleo calyptratus | CCA1 | 26 (Trainor Lab ns2304) | CCA3 | **Realign** (CCA3 tab has 3 gene-model tracks only) |
| Entosphenus tridentatus | JAAVTP0 | 141 NCBI FPM | none in MOOP v2 data yet | Wait for gene set (HELIXER_2026 in datastore) |
| Lampetra richardsoni | LPT | 141 NCBI FPM | none in MOOP v2 data yet | Wait for gene set |
| Astyanax mexicanus | GCA_00037268 (old tab) | 24 (jak15, liver surface/cave) | none | Not now (no gene set) |
| Schmidtea mediterranea | GCA_000691995.1 | 2 (S2F2 intact, + and - strand) | smed_20140614 (is this the same assembly? check) | One sample: not worth a bundle on its own |
| Scolanthus callimorphus | Scal100 | 1 (transcriptome reads, SRR6480803) | Scal100 (same) | One sample, assembly evidence: skip |

## Per organism

### Lampreys (Petromyzon, Entosphenus, Lampetra): the same 141 public samples, three times
The three tabs list the same 141 NCBI runs (`DRR016690_fpmPMZ.bw` / `_fpmETR.bw` / `_fpmLPT.bw`), each aligned to
that tab's genome. **The samples are from different lamprey species**, judging by the NAME prefixes: Pm_ (sea lamprey),
Lc_ (likely Lethenteron camtschaticum) and Lr_ (some end in "?", e.g. `Lr_whole body?`). Counts per species not yet
made (prefix mentions in the Petromyzon tab: Pm 190, Lc 80, Lr 34, over all columns). For an expression bundle, count only each species' own reads against its own genome
(as with Yanai's other animals); cross-species reads map poorly and would show as low expression.
- Values are FPM bigwigs (counts per million): counts need BAMs or a realign from SRA.
- `experiment` is "RNAseq studies" for all 141: the projects (DRP/SRP) must be split into experiments, one bundle each.
- Petromyzon piRNA (University of Kentucky, 25 tracks, COLLABORATOR): small RNA, not per-gene expression (like Bartel).
- ACCESS empty for the 141 (public data, so PUBLIC is likely; confirm).

### Congeria kusceri
15 SRA experiments (SRX10154097..111), tissues (adductor muscle, digestive gland, gonad, ...), 2 tracks each
(University of Trieste / Ruder Boskovic). ACCESS = COLLABORATOR although the reads are in SRA: confirm.
`condition` and `accession` filled; groups = tissue. Look for compbio BAMs (`SRR13767952_Aligned.sortedByCoord.out`).

### Nothobranchius furzeri (killifish): five tabs, three assemblies
- **GCA_0433 tab (GCA_043380555.1 = MOOP's GCF_043380555.1 assembly, NfurGRZ-RIMD11):** Riley Galton development
  series, 60 tracks (`0.5dpf_fwd.bw` / `_rev.bw`, 1 cell, ...): stranded, so ~30 samples. Matches MOOP. Good first candidate.
- **Sheet15:** a near copy of the GCA_0433 tab (same Riley Galton tracks; 19 rows differ). Untitled: merge or delete?
- **GCF_001465895.1 tab (312) + RefSeq10 tab (126):** WEW regeneration (`0dpa`, `14hpa`, ...), aging in fin
  regeneration, Brunet Lab diapause (Stanford, published?), brain; "Gene Expression Combined" rows (64) are merged
  tracks. Old assembly: realign to GCF_043380555.1 (FASTQs from compbio / SRA).
- The GCA_0433 and RefSeq10 tabs use the **old column layout** (`label`, `key`, `developmental-stage`, ...), not the
  TRACK_ID/NAME layout the other tabs use.

### Montipora capitata (coral)
Mcap_2019 assembly; MOOP has HIv3: realign. Three experiments: Putnam lab (URI) development under ocean
acidification (137 tracks), SIMR wild type 0-110 hpf (72), tolerant vs intolerant at 0 hpf (30).
`.pos.rpm.bw` / `.neg.rpm.bw` = stranded. ACCESS empty (SIMR data probably COLLABORATOR; URI data published? confirm).

### Chamaeleo calyptratus
CCA1 tab (Trainor Lab, ns2304): 26 expression tracks + ISO-seq BAM + Omni-C; ACCESS COLLABORATOR (21) / empty (6).
MOOP has CCA3: realign. Names like `s_StowersIlluminaAligned.sortedByCoord.out.bw`, `DTG-OmniC-77_R1_001.fastq.gz.bw`
look like assembly evidence more than an expression experiment: ask Sofia / the lab what the 26 are.

### Astyanax mexicanus
Two tabs (GCA_00037268 old layout with 24 RNA-seq liver tracks, jak15; GCA_01972111 with sequence only) and
"Sheet14" (ATAC-seq, old layout, Astyanax by its columns `cave`, `phenotype`). No Astyanax gene set in MOOP v2.

## Sheet problems found (for Sofia to decide)

- **Table of Contents is missing tabs:** Astyanax (2), Nothobranchius GCA_0433 and RefSeq10, Sheet14, Sheet15,
  Chamaeleo CCA3, Scolanthus... (TOC lists 63). It also says Pteronotus_mesoamericanus has 19 track rows; the tab has 0.
- **Two untitled tabs:** Sheet14 (Astyanax ATAC), Sheet15 (copy of the Nfur GCA_0433 Riley Galton rows).
- **Two column layouts:** most tabs use TRACK_ID/NAME/...; Nfur GCA_0433, Nfur RefSeq10, both Astyanax and
  Sheet14 use the older label/key/... layout. Our drafters read the TRACK_ID layout.
- **Technique spelled two ways:** `RNASeq` and `RNAseq` (and `ChIPSeq`/`ChIPseq`); Petromyzon uses both.
- **ACCESS empty** for most RNA-seq outside Nematostella (lampreys 141 x3, Montipora 239, Nfur, Smed S2F2).
- **Lamprey names with "?"** (`Lr_whole body?`): sample identity uncertain.
- **Nematostella:** `PRJNA287810.286..neg.bw` (two dots) -- check which name the JBrowse file has.
- Most tabs fill only `condition` and `accession`; groups, stage, time and replicate will need filling (as for Nvec).

## Suggested order

1. **Congeria** and **Nothobranchius Riley Galton development**: same assembly as MOOP, small. Find the BAMs.
2. **Petromyzon** (sea lamprey samples only, split by project): find BAMs or realign from SRA.
3. Realign sets: **Montipora** (to HIv3), **Nothobranchius** regeneration/aging/diapause/brain (to GCF_043380555.1),
   **Chamaeleo** (to CCA3, after asking what the samples are).
4. Later: Entosphenus/Lampetra (when their gene sets are in MOOP), Astyanax (no gene set).

**Questions for Sofia:** access level per experiment; where compbio's BAMs/FASTQs are for these projects; is
Schmidtea GCA_000691995.1 the smed_20140614 assembly; what the Chamaeleo CCA1 RNA-seq tracks are; Sheet14/Sheet15.
