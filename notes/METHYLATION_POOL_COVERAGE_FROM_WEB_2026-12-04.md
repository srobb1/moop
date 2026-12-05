# Nematostella DNA methylation — pool, coverage, units (hand-off from web to compute, 2026-12-04)

**For:** the compute-box agent. **Asked by Sofia (2026-12-04).**
Assembly: `Nematostella_vectensis/GCA_033964005.1` (gene set NV2).

## Why

Gene pages now have a closed card, "Chromatin around this gene": a picture of chosen genome-browser
tracks around the gene, each row on a fixed scale (plan: `notes/GENE_PAGE_TRACK_IMAGE_PLAN_2026-12-03.md`).
NV2 has 12 ChIP rows (Technau). **DNA methylation is left out on purpose**, because the current tracks would
mislead a reader:

1. **A blank means two things.** The bigWigs seem to hold % methylated per CpG. Without coverage, "0 %
   methylated" and "no reads here" are drawn the same. On a gene page a gap reads as "unmethylated".
2. **One run is nearly empty.** In the 12-03 test picture one run drew almost nothing: CpGs are sparse and
   coverage per run is low. Five runs exist for the same sample (below).
3. **The unit is a guess.** One CpG reads exactly 100, which suggests percent, but nobody has checked it
   against the Bismark output. The picture needs a fixed, labelled scale, so the unit must be certain.

Biology note for whoever reviews the result: in *Nematostella*, methylation is mainly **gene-body
methylation of transcribed genes** (mosaic), not promoter silencing as in vertebrates — the study below
showed this. A good track should therefore show bodies of expressed genes covered and methylated, with
gaps only where there are no reads.

## The data (from the track sheet, as served by MOOP)

| | |
|---|---|
| Study | Zemach A, McDaniel IE, Silva P, Zilberman D (2010). Genome-wide evolutionary analysis of eukaryotic DNA methylation. *Science* 328:916–919. PMID 20395474 — https://pubmed.ncbi.nlm.nih.gov/20395474/ — https://doi.org/10.1126/science.1186366 |
| Lab | Zilberman Lab, UC Berkeley |
| BioProject | PRJNA122153 |
| Sample (sheet) | adult, whole animal — one condition for all five runs |
| Bisulfite runs (paired-end, `_1` + `_2` fastq each) | SRR042634, SRR042635, SRR042636, SRR060812, SRR063322 |
| Current bigWigs | `SRR042634_1_bismark.bw`, `SRR042635_1_bismark.bw`, `SRR042636_1_bismark.bw`, `SRR060812_1_bismark.bw`, `SRR063322_1_bismark.bw` (track names `Adult-WholeAnimal.bs.1`…`.5`) |
| Grouped track | `combo/methylation_adult_whole_animal.json` ("Methylation Adult Whole Animal", all five) |
| Same study, RNA-seq | SRR042528 (`PRJNA122153.74.pos.bw` / `.neg.bw`, adult) |

## What we ask

1. **Check SRA: one sample or several?** The sheet says all five runs are adult whole animal. Confirm from
   the SRX/BioSample records whether they are one library sequenced more, separate libraries of one sample,
   or different animals. That decides whether pooling is right (expected: yes).
2. **Were both reads aligned?** Every bigWig is named `…_1_bismark.bw`, while Bismark names paired-end
   output `…_bismark_bt2_pe`. This *suggests* only read 1 was aligned, single-end — a guess from the file
   name, not checked. If so, re-align as paired-end: roughly double the usable coverage.
3. **Pool the five runs** into one methylation call per CpG (sum methylated and unmethylated counts across
   runs, e.g. merged Bismark coverage files, then % = meth / (meth + unmeth)). Both strands of a CpG may be
   combined (`--merge_CpG` / `coverage2cytosine --merge_CpG`), say which you chose.
4. **Coverage alongside.** Either a coverage bigWig (reads per CpG, pooled), or the % bigWig masked below a
   minimum coverage (suggest ≥5 reads; state the cut-off in the track name or description). With a mask,
   "blank" honestly means "not measured".
5. **Confirm the unit** of the % track (0–100 vs 0–1) and write it in the track sheet description.
6. **Track sheet rows:** new rows for the pooled % track (and coverage), same metadata as above, with
   `ngs_file` listing all ten fastq files. Keep the five per-run tracks; the browser can still show them.

## Also: units of the Technau ChIP bigWigs (PRJNA200689)

The 12 picture rows use the Technau groups (e.g. `H3K4me3_gastrula-1` = `PRJNA200689.428.bw`,
inputs `PRJNA200689.435–437.bw`). The picture's fixed scales were set by measuring typical maxima
(H3K4me3 10, H3K27ac 8, Pol II 10, p300 4, H3K36me3 4, H3K4me1 3, input 3), but **we do not know the unit**:
raw coverage, reads per million, or fold over input? Please find out from how they were made and put it in the
sheet's description, so the label can say "scale 0–10 RPM" (or whatever it is) instead of a bare number.
If they are raw coverage of libraries of different depth, the two replicates are not on one scale; say so.

Pooled ChIP replicates are **not** needed: the picture overlays the replicates, which is what Sofia chose.

## Not in this note

ATAC-seq into the track pipeline — a separate request.

## How the web side will use it

Admin → Manage JBrowse → Gene page picture: choose the pooled % track (scale 0–100, purple), plus coverage
if it is a separate track. The card's (i) text already explains methylation, and will lose its "0 also means
no reads" caveat once a mask or coverage row is there.

## Compute's answer (2026-12-04)


### Methylation (PRJNA122153, Zemach 2010)
- Source of the 5 served bigwigs: /n/sci/SCI-003939-SBNVEC/bismark/69..73 (Bismark 0.16.3, 2020), genome Nvec200 = MOOP NV2 (30 seqs, same names + lengths).
- One sample: all 5 runs = BioSample SAMN00012668 (GSM497258, adult); 3 libraries (SRX020149, SRX020150, SRX023828). Pooling is right.
- Both reads WERE aligned as pairs (_bt2_pe.bam, directional). But deduplicate_bismark and bismark_methylation_extractor ran WITHOUT -p
  (single-end mode: "alignments analysed 2,935,088" = 2 x 1,467,544 pairs; extractor report "single-end"). Reads are 45 bp, inserts ~110 bp,
  so little overlap: % values roughly right, but redone properly in the pooled run.
- Unit of the served tracks: percent methylated, 0-100 (Bismark bedGraph col 4), per C (strands separate), no coverage filter.
- Coverage per run is very low: run SRR042634 mean 1.3 reads per CpG-strand, 10,616 CpGs with >= 5 reads -> mostly 0/100 single reads.
- Pooled (5 runs, strands joined, estimate from the 2020 .cov files): ~6.7 M CpGs, mean ~9.5 reads, ~5.4 M CpGs with >= 5 reads.
- New pooled run: pool_methylation.sbatch (job 5682369): paired-end dedup + extractor (-p --no_overlap), pool, coverage2cytosine --merge_CpG,
  -> Nvec_adult_methylation_pooled.CpG_pct_min5.bw (0-100, CpGs >= 5 reads) + Nvec_adult_methylation_pooled.CpG_coverage.bw (reads per CpG).
- Not to use: /n/core/Bioinformatics/SIMRbase/Nematostella_vectensis/nemVec_NV2_aligned/Berkeley (Chr13-style names, non-directional).

### Technau ChIP bigwigs (PRJNA200689.4xx.bw)
- Made in /n/sci/SCI-003939-SBNVEC/star_alignments (makeBW.sh): STAR single-end, 36 bp reads, --outWigType bedGraph, default --outWigNorm RPM,
  signal from UNIQUE reads (Signal.Unique.str1), unstranded.
- Unit = RPM: read coverage per base, per million uniquely mapped reads (check: 428 has 20,529,807 unique reads; one read = 0.04871 = 1e6/20.53e6).
- Not fold over input; reads not extended to fragment length (36 bp pileups). Replicates are depth-normalised, so they share one scale.
- STAR was run with RNA-seq settings (spliced alignment allowed); for 36 bp ChIP reads this hardly matters.

Status: pooled run submitted (Slurm job 5682369); bigWigs, sheet rows and the final unit line follow when it finishes. Script: config/chromatin/nvec_pool_methylation.sbatch.

## Compute's answer, part 2 (2026-12-05): pooled methylation tracks are live

Sofia copied both bigWigs to the tracks server, added the sheet rows and set them up on MOOP (2026-12-05).
Full methods and checks: `config/chromatin/NVEC_CHROMATIN_METHODS.md`. Script: `config/chromatin/nvec_pool_methylation.sbatch`
(the run that is served: Slurm 5682681, with the M-bias fix below).

### The tracks (NV2 tab, GCA_033964005.1/methylation/)

| Track ID (file) | Name | Unit | For the picture |
|---|---|---|---|
| `Nvec_adult_methylation_pooled.CpG_pct_min5.bw` | Adult-WholeAnimal.bs.pooled.CpG_pct_min5 | percent methylated per CpG, **0-100** | the methylation row: scale **0-100 %**, purple |
| `Nvec_adult_methylation_pooled.CpG_coverage.bw` | Adult-WholeAnimal.bs.pooled.CpG_coverage | reads per CpG (both strands) | optional coverage row (label "reads per CpG") |

- One value per CpG: the two strands are joined (`coverage2cytosine --merge_CpG`), 5 runs of one adult sample pooled.
- **Only CpGs with >= 5 reads carry a value in the % track. A blank = fewer than 5 reads (not measured), never 0 %.**
  So the card's "0 also means no reads" caveat can go; a 0 in this track is a measured 0.
- Coverage track: every CpG with any read; mean 6.9 reads per CpG. 4.75 M of 6.92 M covered CpGs have >= 5 reads.
- Sheet `summary` of each row says the unit and the cut-off (for the track description).

### What changed vs the first pooled run (12-04)
- M-bias: read 1 position 2 read ~30 % methylated (others ~9 %), and in 3 of the 5 runs the first ~30 bases of read 2 read near 0 %:
  library artefacts. Those positions are now ignored (`--ignore 2`, `--ignore_r2 3` or `30`). M-bias is flat afterwards (7-12 %).
- Per-run CpG methylation now 8.2-10.5 % (was 6.6-10.4 %); per CpG the two runs agree (Pearson r = 0.995).
- CHG / CHH: 0.07-0.13 % per run = bisulfite non-conversion (conversion >= 99.9 %). No non-CpG tracks made: nothing to show.

### What the data look like (useful for the card's (i) text)
- Gene bodies 11.7 %, promoters (1 kb upstream) 1.3 %, intergenic 2.8 % (mean of per-CpG values, CpGs >= 5 reads, NV2 genes).
- Of 20,329 genes with >= 20 covered CpGs, ~60 % are below 10 %; the methylated ~40 % have a median of 34 %.
  This is the known gene-body methylation of *Nematostella* (Zemach et al. 2010): expressed gene bodies methylated, promoters not.

### The 5 per-run tracks (`SRR0xxxxx_1_bismark.bw`, grouped `combo/methylation_adult_whole_animal.json`)
Compute recommends removing them (Sofia's call; check the sheet for what she did). They are technical splits of the same sample,
not replicates; each has ~1.3 reads per CpG strand, so single-read 0/100 calls; strands separate; made in single-end mode;
no M-bias handling (3 runs read low). Even redone, one run is too thin to read per CpG. If a row is removed, its combo track goes too.
The per-CpG count table (`Nvec_pooled.CpG_report.merged_CpG_evidence.cov.gz`, methylated + unmethylated reads per CpG) can go
on a downloads page if anyone wants raw numbers; say if you want it.

### For the web side
1. Gene page picture for NV2: add the `CpG_pct_min5` track, scale 0-100, unit "%"; coverage row optional.
2. Drop the "0 also means no reads" caveat from the card's (i) text; say instead "blank = fewer than 5 reads".
3. If the per-run tracks were removed: check nothing else (picture settings, combo lists) still points at them.
