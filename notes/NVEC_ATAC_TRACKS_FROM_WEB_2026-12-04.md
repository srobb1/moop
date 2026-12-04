# Nematostella ATAC-seq from SRA → genome-browser tracks (hand-off from web to compute, 2026-12-04)

**For:** the compute-box agent. **Asked by Sofia (2026-12-04).**
Assembly: `Nematostella_vectensis/GCA_033964005.1` (NV2). Nothing ATAC is on the site today (no track
config mentions it, checked 12-04).

## Why

Gene pages have a picture card, "Chromatin around this gene" (`notes/GENE_PAGE_TRACK_IMAGE_PLAN_2026-12-03.md`),
with Technau ChIP rows at gastrula (24 hpf), planula (96 hpf) and adult female. Open chromatin (ATAC) is
the natural partner of H3K27ac and p300: an accessible region with those marks is a strong candidate
enhancer or promoter. These tracks are for the genome browser first; Sofia then picks rows for the picture.

## The data (SRA, checked 12-04; all *Nematostella vectensis*)

Search: SRA `"Nematostella vectensis"[Organism] AND "ATAC-seq"[Strategy]` → 6 BioProjects. Three are used:

### A. Adult, bulk — Sebé-Pedrós lab, PRJNA378226 (SRP101436), single-end, NextSeq 500
Companion to Sebé-Pedrós et al. 2018, Cell — https://doi.org/10.1016/j.cell.2018.05.019 (GEO samples GSM2942627–32).
200,000 cells per library.

| Run | SRX | Sample | Track name |
|---|---|---|---|
| SRR6502904 | SRX3591593 | adult whole animal rep1 | `ATAC_adult-1` |
| SRR6502905 | SRX3591594 | adult whole animal rep2 | `ATAC_adult-2` |
| SRR6502906 | SRX3591595 | ELAV+ cells (neurons) rep1 | `ATAC_adult_ELAVpos-1` |
| SRR6502907 | SRX3591596 | ELAV+ cells rep2 | `ATAC_adult_ELAVpos-2` |
| SRR6502908 | SRX3591597 | ELAV− cells (non-neurons) rep1 | `ATAC_adult_ELAVneg-1` |
| SRR6502909 | SRX3591598 | ELAV− cells rep2 | `ATAC_adult_ELAVneg-2` |

### B. Gastrula 25 hpf, bulk — de Mendoza lab (QMUL), PRJNA1320626 (SRP617739), paired-end, NovaSeq X
Released 2026-07; paper not identified yet — find it from GEO (GSM9223099 / GSM9223100) and fill in `citation`.
**Only the two DMSO controls** (the GSK-treated, F1 and MO samples are perturbations, not for a gene page).

| Run | SRX | Sample | Track name |
|---|---|---|---|
| SRR35264226 | SRX30366456 | 25 hpf DMSO rep1 (34.0 Gb) | `ATAC_gastrula_25hpf-1` |
| SRR35264225 | SRX30366457 | 25 hpf DMSO rep2 (32.4 Gb) | `ATAC_gastrula_25hpf-2` |

~33 Gb each is far deeper than needed for a browser track; downsampling to ~50 M read pairs is fine
if disk/time matter (say so in the description if done).

### C. Gastrula + adult, single-cell — Sebé-Pedrós lab (CRG), PRJNA1249376 (SRP577940), PHASE 2
"Decoding cnidarian cell type gene regulation", released 2025-11, ~60,000 cells. 10x scATAC: barcoded reads,
so not the bulk pipeline. Gastrula: SRR33086982 (fresh, GSM8903708), SRR33086981 (fixed, GSM8903709). Adult:
SRR33086980–SRR33086964 (17 runs, GSM8903710–26); ELAV-sorted: SRR33086963–59; multiome ATAC: SRR33086958.
**First check GEO for processed fragment files and which assembly they are on** — if on NV2, a pooled
("pseudobulk") bigWig per stage needs no alignment at all. Per-cell-type tracks are a later idea.

### Not used
PRJNA471067 and PRJNA598421 (Bar-Ilan: circadian time points; heat stress) — conditions too specific for a
gene page. PRJNA667495 (Vienna, one sample "nvatac1", no description) — check what it is before using.

**No planula ATAC was found** — the picture's planula rows will have no ATAC partner.

## Pipeline (bulk, sets A and B)

- **Genome:** NV2 `genome.fa` from the organism directory. ⚠️ NV2 has **no mitochondrial sequence**
  (30 sequences: chr1–15, chrUn1–15). ATAC libraries are often 20–60 % mtDNA. Align against NV2 **plus**
  the *Nematostella* mitochondrial genome (RefSeq NC_008164 — confirm the accession) as a decoy, then drop
  reads on it; otherwise they pile onto nuclear copies of mtDNA (NUMTs) as false peaks.
- **Trim** Nextera adapters (CTGTCTCTTATACACATCT) — fastp or Trim Galore.
- **Align:** bowtie2 `--very-sensitive -X 2000` (paired, set B); single-end for set A.
- **Filter:** MAPQ ≥ 30, properly paired (B), drop mito decoy, mark + remove PCR duplicates (Picard or samtools markdup).
- **Tn5 shift** (+4 / −5), e.g. `alignmentSieve --ATACshift` (deepTools).
- **bigWig:** `bamCoverage --normalizeUsing CPM --binSize 10` — one per replicate. **Unit = CPM**, the same for
  every ATAC track; write it in the description ("ATAC-seq, CPM, 10 bp bins"). Same chromosome names as NV2.
- **QC to report** (one line per replicate in the reply): reads in, % aligned, % mito, % duplicates, reads
  kept, TSS enrichment (should be clearly > 1; the gene set's TSSs from the NV2 GFF). A failed replicate is
  reported, not loaded.
- Optional: MACS2 peaks per stage (`--nomodel --shift -100 --extsize 200`) as a BED track — useful in the
  browser, not needed for the picture.

## Track naming and sheet rows

- Folder on the tracks server: `Nematostella_vectensis/GCA_033964005.1/atac/`
  (served as `https://tracks.stowers.org:8080/moop/data/tracks/Nematostella_vectensis/GCA_033964005.1/atac/<file>.bw`,
  same layout as `methylation/` and `bulk_align/`).
- File names: `<SRR>.atac.cpm.bw` (traceable to the run).
- Sheet columns, matching the existing Technau/Zilberman rows: `technique` = **ATACSeq** (the picture colours
  ATAC teal by this value), `data_type` = Chromatin accessibility, `institute`, `source` (lab), `experiment`
  (study title), `stage` / `stage_detail` / `time_point` (adult / — / — ; embryo / gastrula / 25 hpf), `tissue`
  (whole animal, or ELAV+ / ELAV− cells), `summary`, `citation` (PMID:… or doi), `bioproject`, `ngs_file`
  (the fastq names), ACCESS = **PUBLIC** (published data; the picture can only use PUBLIC tracks).
- Grouped (combo) tracks, one per condition, replicates as one group each (the picture overlays replicates):
  ```
  # ATAC gastrula 25 hpf
  ## teal: 25 hpf
  ATAC_gastrula_25hpf-1
  ATAC_gastrula_25hpf-2
  ### end
  ```
  and the same for `ATAC adult`, `ATAC adult ELAV+`, `ATAC adult ELAV-`.
  ⚠️ Do **not** start a replicate's name with "Input" — the picture treats names starting `Input_` as the control.
  ATAC has no input, which the picture handles.

## Checklist (Sofia: tick these off)

1. [ ] Find the de Mendoza paper (GEO GSM9223099) and confirm the DMSO samples are untreated controls at 25 hpf.
2. [ ] Download set A (6 runs, SE) and set B (2 runs, PE) with `fasterq-dump` / `prefetch`.
3. [ ] Get the *Nematostella* mitochondrial genome; build the bowtie2 index of NV2 + mito decoy.
4. [ ] Trim adapters.
5. [ ] Align (bowtie2 `--very-sensitive`, `-X 2000` for PE).
6. [ ] Filter: MAPQ ≥ 30, proper pairs, drop mito, remove duplicates.
7. [ ] Tn5 shift.
8. [ ] Make one CPM bigWig per replicate (`bamCoverage --normalizeUsing CPM --binSize 10`).
9. [ ] QC table (aligned %, mito %, duplicates %, kept reads, TSS enrichment); drop failed replicates.
10. [ ] Check the bigWig chromosome names match NV2 (`bigWigInfo -chroms`).
11. [ ] Copy the bigWigs to the tracks server, folder `Nematostella_vectensis/GCA_033964005.1/atac/`; readable by the web server.
12. [ ] Add one sheet row per bigWig (all metadata columns, ACCESS PUBLIC, technique ATACSeq).
13. [ ] Add the 4 grouped tracks (`# ATAC …` / `## teal: …` / `### end`).
14. [ ] Sync the sheet (`generate_tracks_from_sheet.php`, dry run first; fix every reported problem).
15. [ ] Open the genome browser on a known gene (e.g. Brachyury) and check the tracks draw, peaks at promoters.
16. [ ] Phase 2: scATAC (set C) — check GEO for fragment files and their assembly, then pooled gastrula + adult tracks.
17. [ ] Optional: MACS2 peak BED tracks.
18. [ ] Tell web: the track ids, the CPM unit, typical peak heights → Sofia adds ATAC rows to the gene-page
       picture (Admin → Manage JBrowse → Gene page picture) with a fixed scale; web adds ATAC to the card's (i) text.
19. [ ] Sofia commits the site-data repo after the sheet sync.
