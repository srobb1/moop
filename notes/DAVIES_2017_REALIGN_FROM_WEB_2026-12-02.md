# Davies 2017 embryo RNA-seq — re-quantify from SRA (hand-off from web to compute, 2026-12-02)

**For:** the compute-box agent. **Asked by Sofia (2026-12-02).**

## Why

The live bundle `Schmidtea_mediterranea/smed_20140614/smed_20140614/expression/Davies_2017_embryogenesis`
holds **RPKM as deposited in GEO** (GSE82280, edgeR `rpkm()`). There are no read counts, so:

- It is the one experiment on the site whose values are not TPM, and gene pages put the
  same TPM-based words on it (off / low 1–10 / medium 10–100 / high ≥100). In RPKM those cut-offs
  mean something different. Its sample columns sum to 340,000–6,000,000, not 1,000,000.
- It cannot be compared with any other experiment, and it carries the spec's only "no counts.tsv"
  exception (checker warning 21).
- GEO's table has 35,262 genes; the gene set has 36,035. 773 genes show "no data" for no
  biological reason.

Re-quantifying the raw reads gives counts + TPM for every gene and removes all three problems.

## The reads (checked against SRA 2026-12-02)

`notes/DAVIES_2017_SRA_RUNS_2026-12-02.tsv`: one row per sample, with our `sample_id`, group,
GSM, BioSample, SRX and **SRR**. It joins cleanly: 40 runs, **exactly one run per sample**, every
SRX and BioSample matches our `samples.tsv`.

| | |
|---|---|
| BioProject / study | PRJNA324545 / SRP076161 (PMID 28072387, Davies et al. 2017 eLife) |
| Runs | SRR3629913 – SRR3629952 (40) |
| Layout | **single-end**, RNA-Seq / cDNA |
| Read length | 50 bp (36 runs, HiSeq 2000); **51 bp for the 4 sexual adults SX_1–4 (HiSeq 2500)** |
| Depth | 12.9 M – 25.5 M reads per run (median 18.2 M) |
| Size | 21.7 GB as .sra |

**Biology flag:** the 4 sexual-adult samples were sequenced separately (other machine, other read
length). Any difference between SX and the other groups is partly that batch, and re-alignment
cannot remove it. Say so in `provenance.json`; it is worth one line in the experiment's summary.

## The reference

smed_20140614 is a **transcriptome assembly**, not a genome: its `genome.fa` IS the 36,035
transcripts. In the gene set every gene has exactly one transcript:
`SMED30015584` (transcript) → `gene-SMED30015584` (gene). Rows of the bundle must be the **gene**
ids (`gene-SMED…`), as now; a transcript id would match no gene page (checker rule 8).

## Suggested method (compute's call)

- **salmon** quant against the 36,035 transcripts (selective alignment; decoys not applicable),
  `-l A` so salmon reports the library strandedness. Record it; the paper does not state it.
- Gene = its one transcript, so `tpm.tsv` = salmon TPM with ids renamed to `gene-` + id;
  `counts.tsv` = salmon NumReads **rounded to whole numbers** (the spec requires integers); say so in
  provenance. Write `qc.tsv` from salmon's mapping rate per sample.
- The original analysis (bowtie `--best --strata -v 2 -m 5`, custom counting) is in GEO's sample
  records if a like-for-like comparison is wanted.
- **Sanity check before shipping:** per sample, Spearman correlation of the new TPM against GEO's
  RPKM should be high (>0.9) for genes in both. A low one means a mislabelled run, which matters more
  than any number here.

## The bundle

- **Replace** the experiment in place: same folder `Davies_2017_embryogenesis`, same `sample_id`s
  (`Y_1` … `C4_4`), same `samples.tsv` rows and order. Add a `run_accession` column with the SRR.
  Keeping the folder name keeps its access rule and its featured setting on the site.
- `experiment.json`: `unit` → `TPM`; rewrite `summary` (it currently says "Values are RPKM as
  deposited in GEO … read counts were not deposited"). Keep label and citation.
- `provenance.json`: SRA source, salmon version and command, strandedness found, the rounding, the
  SX batch note, the correlation check.
- Run `config/expression/check_expression_bundle.pl`; expect no errors and no warning 21 or 22.
- Then the spec's "no counts.tsv" exception for Davies can go.

## Running it

Per Stowers HPC policy, Sofia submits any sbatch job herself. Name processes with "Claude" and the
username. 40 single-end runs of ~18 M reads against a 36k-transcript index is small.
