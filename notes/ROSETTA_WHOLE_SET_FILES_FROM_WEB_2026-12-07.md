# Rosetta Stone whole-set files -- from web, for compute (2026-12-07)

## Why
A researcher asked for the full dd_Smed_v4 -> S3 h1/h2 + dd_Smes_v2 mapping (26,561 ids from the Fincher 2018 matrix).
The Rosetta Stone tool takes 500 ids at a time. Sofia decided (12-07):
1. **Compute generates whole-set mapping files** with every crosswalk build, shipped into each hub's gene-set folder,
   so they show up on the Downloads page (it lists every file in a gene-set folder; .sqlite/.json/indexes excepted).
2. Web adds a "download the whole set" route to the Rosetta Stone page that points at those files.
3. Web adds the crosswalk sources to MOOPmart as extra annotation columns ("IDs in other sources", per gene).

## One-off already on the site (web, 12-07) -- please do not delete it until your file replaces it
`organisms/Schmidtea_mediterranea/schMedS3h1/schMedS3h1_WBPS19/dd_Smed_v4_to_S3_genes_and_dd_Smes_v2.tsv`
(38,847 rows; 38,633 contigs; 22,043 on an h1 gene; 9,839 one-to-one). It was made read-only from the live
crosswalk.sqlite + organism.sqlite by a scratch script. Its columns and `#` header are the model for the file below.

## The file to generate (proposal; change names if you have better ones, then tell web)
**One file per hub, per organism**, in the hub's gene-set folder (`<Org>/<assembly>/<gene_set>/`), so it inherits that gene
set's access rules on the Downloads page:

    <gene_set>.rosetta_stone.tsv        e.g. schMedS3h1_WBPS19.rosetta_stone.tsv
    (gzip it if it is over ~50 MB: <gene_set>.rosetta_stone.tsv.gz. The Downloads page serves .gz as is.)

Long format, one row per (source id, reference gene in this hub); a `#` header block like the one-off file's (what each
column means, crosswalk build date, "ids are inferred through the shared reference gene").

| column | meaning |
|---|---|
| source | seq_id_source, e.g. dd_Smed_v4, dd_Smes_v2, GPL14150 |
| id | the source id, **primary spelling only** (not the alias forms dd_N / dd_N_0_1 the crosswalk also stores for lookup) |
| status | mapped, or the `unlinked.reason` (no_gene_at_locus, no_cds, cds_overlap_short, did_not_align) |
| ref_gene | the hub gene (empty if unlinked) |
| ref_gene_name, ref_gene_description | from organism.sqlite, like the one-off file |
| ref_transcripts | the hub's own transcripts on that gene (= protein ids) |
| genes_for_this_id | how many hub genes this id reaches |
| ids_on_this_gene | how many ids OF THE SAME SOURCE are on that gene |
| one_to_one | yes when both of the two counts above are 1 |
| unlinked_location | assembly:seqid:start-end:strand for unlinked rows |

Rules:
- Same visibility as the tool: leave out sources that `moop_crosswalk_row_visible()` would hide on the site (or ask web for the list).
- Unlinked ids belong in the file of the hub whose assembly they aligned to (`unlinked.assembly`). Ids that did not align
  go in every hub's file once, so nobody thinks they were forgotten.
- Rebuild the files whenever crosswalk.sqlite is rebuilt, and ship them with it (copy2moop). A stale file next to a new
  crosswalk would disagree with the tool.
- A non-gene-set hub (Smed `smed_20140614`, a transcriptome) works the same way: its own folder.

## What web will do
- Rosetta Stone page: a "Download a whole set" section listing these files for the chosen organism (live from disk,
  so a new organism needs no web change). Until your files exist it lists only the one-off.
- MOOPmart: per gene, a column per crosswalk source ("IDs in other sources"), read from crosswalk.sqlite directly
  (gene-centric; it does not need your files).

Please answer in a note: file name OK? Primary-spelling rule possible (do you know which spelling is primary)? When?
