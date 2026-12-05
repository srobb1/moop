# Nematostella vectensis chromatin tracks: methods

Genome for all tracks: NV2 (GCA_033964005.1), the assembly MOOP serves (30 sequences).
Written 2026-12-04; update this file whenever a track is remade.

---

## 1. DNA methylation, adult, pooled (whole-genome bisulfite sequencing)

### Data
- Zemach et al. 2010, *Science* 328:916 ("Genome-wide evolutionary analysis of eukaryotic DNA methylation"), Zilberman lab.
- SRA BioProject PRJNA122153; one biological sample: BioSample SAMN00012668 (GEO GSM497258, adult).
- 3 libraries (SRX020149, SRX020150, SRX023828), 5 paired-end runs, directional:

| Run | Read length | Pairs | Unique pairs (mapping) |
|---|---|---|---|
| SRR042634 | 45 | 6,644,134 | 1,467,544 (22.1%) |
| SRR042635 | 51 | 15,089,784 | 4,918,692 (32.6%) |
| SRR042636 | 51 | 17,731,638 | 4,603,351 (26.0%) |
| SRR060812 | 51 | 17,156,030 | 4,968,177 (29.0%) |
| SRR063322 | 51 | 17,745,682 | 4,532,704 (25.5%) |

- Local FASTQ copies: /n/core/Bioinformatics/SIMRbase/Nematostella_vectensis/raw_data/Berkeley/PRJNA122153/nematostella_bisulfite/

### Alignment (2020, reused)
- /n/sci/SCI-003939-SBNVEC/bismark/69..73 (script `runBismark`).
- Bismark v0.16.3 with Bowtie 2, paired-end, directional; options `-q --score-min L,0,-0.2 --ignore-quals --no-mixed --no-discordant --maxins 500`.
- Bisulfite genome built from Nvec200 = NV2 (same sequence names and lengths, checked 2026-12-04).
- No adapter/quality trimming before alignment (read-end bias handled at the methylation-call step, below).

### Methylation calls and pooling (2026-12, `nvec_pool_methylation.sbatch`, Bismark v0.23.0, samtools 1.18, UCSC tools)
1. `deduplicate_bismark -p --bam` on each run's paired-end alignment (PCR duplicates: 0.3-0.7% per run).
2. `bismark_methylation_extractor -p --no_overlap --ignore 2 --ignore_r2 N --gzip`:
   paired-end mode, overlapping mate bases counted once.
   Positions ignored because of M-bias (library end-repair artefacts seen in the M-bias plots):
   - read 1, position 1-2 in all runs (position 2 reads ~30% methylated against ~8-11% elsewhere);
   - read 2, positions 1-3 in SRR042634 and SRR042635 (N=3);
   - read 2, positions 1-30 in SRR042636, SRR060812, SRR063322 (N=30): there read 2 positions 4-~30 read 0.1-2% methylated
     while the rest of the read and read 1 read ~8%.
3. `bismark2bedGraph` on the CpG calls of all 5 runs together (methylated/unmethylated counts summed per C).
4. `coverage2cytosine --merge_CpG`: the two strands of each CpG joined into one value.
5. Tracks (UCSC `bedGraphToBigWig`):
   - `Nvec_adult_methylation_pooled.CpG_pct_min5.bw`: percent methylated (0-100) per CpG, only CpGs with >= 5 reads.
     A blank means "not measured" (fewer than 5 reads), not 0%.
   - `Nvec_adult_methylation_pooled.CpG_coverage.bw`: reads per CpG (both strands), all CpGs with any read. Use as the coverage mask.

### Results and checks (served run: slurm 5682681, 2026-12-04, with the M-bias fix; checked 2026-12-05)
Output: dev/smr_dev/nvec_methylation/out/. The first pooled run without the M-bias fix (slurm 5682403) is kept in out_v1/ for comparison.
Region means are the plain mean of per-CpG % over CpGs with >= 5 reads. Gene = `gene` lines of the datastore NV2 genes.gff
(24,526 genes); promoter = 1 kb upstream of the gene start, not inside any gene; intergenic = the rest.

| | First run (no M-bias fix) | Served run (M-bias fix) |
|---|---|---|
| CpGs with reads | 7.03 M | 6.92 M |
| CpGs with >= 5 reads | 5.45 M | 4.75 M |
| Mean reads per CpG | 8.4 | 6.9 |
| CpG methylation per run (Bismark report) | 6.6-10.4% | 8.2-10.5% |
| CHG / CHH methylation per run | 0.1% / 0.1% | 0.1% / 0.1% |
| Mean % per CpG (>= 5 reads) | 8.7% | 9.3% |
| CpGs < 10% / > 80% | 86.7% / 5.1% | 86.4% / 6.3% |
| Gene bodies | 11.1% | 11.7% |
| Promoters (1 kb) | 1.2% | 1.3% |
| Intergenic | 2.6% | 2.8% |
| Genes with >= 20 covered CpGs | 20,859 | 20,329 |
| ... of those < 10% methylated | 60.2% | 59.5% |
| ... median of the >= 10% genes | 32.5% | 34.1% |

- PCR duplicates removed: 0.3-0.7% per run.
- M-bias after the fix: CpG methylation flat along both reads in every run (about 7-12%); the R1 position-2 spike and the
  low R2 start in SRR042636 / SRR060812 / SRR063322 are gone. The per-run CpG levels, which were 6.6-7.9% in those three runs
  before, now agree with the other two (8.2-10.5%).
- Same CpGs in both runs (4.75 M with >= 5 reads in both): Pearson r = 0.995; 0.36% of CpGs differ by more than 20 points.
  The fix costs ~13% of CpGs at >= 5 reads (ignored R2 bases) and raises values slightly, as expected.
- Pattern: low promoters and intergenic DNA, methylated gene bodies in ~40% of genes (the known gene-body methylation of
  *Nematostella*, Zemach et al. 2010).

### Replaces
- The 5 single-run tracks `SRR0xxxxx_1_bismark.bw` (2020): extracted in single-end mode, strands separate, no coverage filter,
  ~1.3 reads per CpG, so mostly 0 or 100 from single reads.
- Do not use /n/core/Bioinformatics/SIMRbase/Nematostella_vectensis/nemVec_NV2_aligned/Berkeley (other chromosome names, non-directional run).

---

## 2. Histone marks, p300, Pol II (Technau lab ChIP-seq, `PRJNA200689.4xx.bw`)

### Data
- Schwaiger et al. 2014, *Genome Research* 24:639 ("Evolutionary conservation of the eumetazoan gene regulatory landscape").
- SRA BioProject PRJNA200689; single-end 36 bp; H3K4me1/2/3, H3K27ac, H3K36me3, p300, Pol II, input; 2 replicates each.
- Sample key (number -> SRR): /n/sci/SCI-003939-SBNVEC/star_alignments/key (e.g. 428 = SRR836027, 435 = SRR836035).

### Processing (/n/sci/SCI-003939-SBNVEC/star_alignments, `makeBW.sh`)
- STAR alignment to NV2, default (RNA-seq) settings; spliced alignment was allowed, which hardly matters for 36 bp ChIP reads.
- Signal: STAR `--outWigType bedGraph`, default `--outWigNorm RPM`, from uniquely mapped reads (`Signal.Unique.str1`), unstranded,
  then bedGraph -> bigWig.
- Unit: RPM = read coverage per base per million uniquely mapped reads (check: library 428 has 20,529,807 unique reads, its smallest
  value is 0.0487 = 1e6/20.53e6).
- Not normalised to input, reads not extended to fragment length (36 bp pileups). Each library is normalised to its own depth,
  so replicates share one scale.
