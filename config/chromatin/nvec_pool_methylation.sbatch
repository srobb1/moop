#!/bin/bash
#SBATCH --job-name=Claude_smr_nvec_meth_pool
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --chdir=/n/sci/SCI-004223-SBGENOMES/dev/smr_dev/nvec_methylation
#SBATCH --output=pool_methylation_%j.log
# Nematostella NV2 (GCA_033964005.1) DNA methylation, Zemach et al. 2010 (PRJNA122153, BioSample SAMN00012668).
# Redo the steps after alignment, PAIRED-END this time, and pool the 5 runs:
#   The 2020 run (/n/sci/SCI-003939-SBNVEC/bismark/69-73) aligned pairs, but deduplicate_bismark and
#   bismark_methylation_extractor were run without -p (single-end mode), so mates were treated as separate reads.
# Input : the original paired-end alignments <run>_1_bismark_bt2_pe.bam (Bismark 0.16.3, directional, genome = NV2 chr names).
# Output: out/ Nvec_adult_methylation_pooled.CpG_pct_min5.bw   (% methylated CpG, 0-100, only CpGs with >= 5 reads)
#              Nvec_adult_methylation_pooled.CpG_coverage.bw   (reads per CpG, both strands joined)
#         + per-run deduplication / extractor reports, the pooled CpG coverage file (.cov.gz)
set -euo pipefail
module load bismark/0.23.0 samtools/1.18 ucsc/ucsc
SRC=/n/sci/SCI-003939-SBNVEC/bismark
GENOME=/n/sci/SCI-004223-SBGENOMES/dev/smr_dev/moop/build_and_load_db/v2/data/Nematostella_vectensis/GCA_033964005.1/genome.fa
MIN=5
N=${SLURM_CPUS_PER_TASK:-8}
W=$(pwd)
# keep the previous result for comparison
if [ -d out ] && [ ! -d out_v1 ]; then mv out out_v1; fi
rm -f work/Nvec_pooled* work/pct.bg work/cov.bg
mkdir -p work out gfolder
ln -sf "$GENOME" gfolder/NV2.fa
cut -f1,2 "$GENOME.fai" > work/chrom.sizes
# M-bias (12-04, from the v1 run in out_v1/): R1 position 2 reads ~30% (others ~8-11%) in every run;
# R2 positions 1-3 are off in every run, and in SRR042636, SRR060812, SRR063322 R2 positions 4-~30 read 0.1-2%
# (rest of the read ~8%): library artefacts, not biology. Those positions are ignored below.
declare -A IGN_R2=( [SRR042634]=3 [SRR042635]=3 [SRR042636]=30 [SRR060812]=30 [SRR063322]=30 )
for d in 69 70 71 72 73; do
  b=$(ls $SRC/$d/*_1_bismark_bt2_pe.bam); run=$(basename $b _1_bismark_bt2_pe.bam)
  echo "== $run $(date)"
  # Bismark output is name-ordered with mates together: dedup in paired mode (skipped if already done)
  [ -s "work/${run}_1_bismark_bt2_pe.deduplicated.bam" ] || deduplicate_bismark -p --bam --output_dir work "$b"
  bismark_methylation_extractor -p --no_overlap --ignore 2 --ignore_r2 "${IGN_R2[$run]}" \
      --gzip --parallel $((N/2)) --buffer_size 8G \
      -o work "work/${run}_1_bismark_bt2_pe.deduplicated.bam"
done
echo "== pool $(date)"
# all 5 runs' CpG calls -> one coverage file (meth/unmeth counts summed per C)
bismark2bedGraph --buffer_size 8G --dir work -o Nvec_pooled.bedGraph work/CpG_O[TB]_*_1_bismark_bt2_pe.deduplicated.txt.gz
# join the two strands of each CpG (needs the genome)
coverage2cytosine --merge_CpG --gzip --genome_folder gfolder --dir work -o Nvec_pooled \
    work/Nvec_pooled.bismark.cov.gz
M=$(ls work/Nvec_pooled*merged_CpG_evidence.cov.gz)
# cov columns: chr start end pct meth unmeth  (1-based)
zcat "$M" | awk -v m=$MIN 'BEGIN{OFS="\t"} ($5+$6)>=m {print $1,$2-1,$3,$4}' | LC_ALL=C sort -k1,1 -k2,2n > work/pct.bg
zcat "$M" | awk 'BEGIN{OFS="\t"} {print $1,$2-1,$3,$5+$6}'              | LC_ALL=C sort -k1,1 -k2,2n > work/cov.bg
bedGraphToBigWig work/pct.bg work/chrom.sizes out/Nvec_adult_methylation_pooled.CpG_pct_min${MIN}.bw
bedGraphToBigWig work/cov.bg work/chrom.sizes out/Nvec_adult_methylation_pooled.CpG_coverage.bw
cp "$M" out/
cp work/*deduplication_report.txt work/*splitting_report.txt work/*M-bias.txt out/ 2>/dev/null || true
echo "CpGs total: $(zcat $M | wc -l)   with >= $MIN reads: $(wc -l < work/pct.bg)" | tee out/summary.txt
bigWigInfo out/Nvec_adult_methylation_pooled.CpG_pct_min${MIN}.bw | tee -a out/summary.txt
echo "done $(date)"
