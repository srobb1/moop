# Chromatin tracks (compute side)

`nvec_pool_methylation.sbatch` -- Nematostella NV2 DNA methylation (Zemach et al. 2010, PRJNA122153): paired-end deduplication and
methylation calls from the 2020 Bismark alignments, the 5 runs pooled, CpG strands joined; writes a % methylated bigWig (0-100, CpGs
with >= 5 reads) and a coverage bigWig. Answers: notes/METHYLATION_POOL_COVERAGE_FROM_WEB_2026-12-04.md ("Compute's answer").
