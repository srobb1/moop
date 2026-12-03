# Expression bundles for every track sheet -- plan (2026-12-03)

**Goal (Sofia):** do for all of her track sheets what was done for Nematostella. Most data is in-house
sequencing; the hope is to count from the compbio alignments rather than realign.

## Where Nematostella ended (2026-12-03)

All RNA-seq in the Nvec sheet (`1RmSAkjrtZTw6VhpKJBH0HfG5F4VMtPEzXUSOhJLiPBM`, gid 1331908411) is live:
17 bundles in NV2. Sheet vs bundle sample counts all match or differ only by samples left out on purpose
(Reitzel 2 + 4 and Yanai 5 near-empty libraries; Technau _ss 453/458; Smith read 1/read 2 tracks -> one
sample per library). 11 of 17 were counted from existing STAR alignments unchanged.
Not bundled: Bartel Lab small RNA (32 tracks; not per-gene expression), Aligned Reads rows (BAMs of the same
samples). Sheet typo: `PRJNA287810.286..neg.bw` (two dots) -- check which name the JBrowse file has.

## When existing (compbio) alignments can be used as they are

1. **Same genome as the MOOP gene set** (check the BAM header @SQ names/lengths against the gene set's
   genome). Different assembly or version -> realign. Most important check.
2. **Paired-end aligned as pairs.** Smith (R1/R2 as separate samples) and Technau (interleaved FASTQ as
   single-end) had to be realigned (config/expression/realign/).
3. **One BAM per library**, and the sheet says which sample it is (we count from BAMs, not bigwigs).
4. **Right species only** (Yanai's project also held Amphimedon and Mnemiopsis runs -> links folder).

No realign needed, a setting instead:
- **3'-end libraries** (Tag-Seq, QuantSeq, CEL-Seq, 10x) -> `"unit": "CPM"`. Ask compbio / the core for the
  kit; reads starting NNNN+GGG with poly-A, or most reads in the 3'-most tenth of genes, also tell.
  (Tag-Seq also needs trimming before alignment: Reitzel, cutadapt.)
- **Strand**: measured per sample by count_expression.pl; nothing to set.

Usual fixes were sheet work: mislabelled tracks, typos, group names (sentence case for Gibson, `24hpf` without a
space), `time` column for time courses, `treatment`/`condition`/`sample_type` for series.

## Steps per sheet

1. **Inventory first, no counting**, one table per sheet: RNA-seq experiments and sample counts; BAM exists per
   sample; genome in the BAM header vs the MOOP gene set; paired aligned as pairs; 3'-end library?
   -> each experiment marked "count now" or "realign".
2. **Access level per experiment with Sofia before shipping** (in-house, often unpublished: COLLABORATOR vs PUBLIC).
3. Bundles in batches: draft (draft_expression_metadata.pl, or a named-folder drafter as for Gibson/Reitzel),
   groups/time with Sofia, count_expression.pl, checker, copy2moop dry run, Sofia ships.

## Needed from Sofia to start

- The list of sheets (organism + Google sheet id/gid). Only the Nvec sheet is known so far.
- Where compbio's alignments live for each (Nvec: /n/sci/SCI-003939-SBNVEC/star_alignments and MOLNG/<project>/).
