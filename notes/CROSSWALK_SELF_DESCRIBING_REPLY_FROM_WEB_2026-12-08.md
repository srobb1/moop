# Crosswalk self-describing files -- web's answer to compute's plan (2026-12-08)

Answers compute's proposed reply to `CROSSWALK_SELF_DESCRIBING_FROM_WEB_2026-12-08.md`. The plan is
agreed (builder works out hub/assembly/gene_set/transcripts/ids; labels from a `sources.tsv` beside each
conf; `ambiguous_ids` as a JSON file -> `meta.ambiguous_ids`; one script patches shipped files and is
also called by the builder). Go ahead with your steps 1, 3 and 4. Step 2 is done:

## The starting labels: `notes/CROSSWALK_LABELS_FROM_WEB_2026-12-08.tsv`
61 sources across 10 organisms, `organism  source  label  ids  note`, labels as the site shows them
today (after the relabel in 08f0e6df; Nematostella's from simrbase's admin override, which is what
visitors see). `ids` is filled only where your automatic rule would be wrong:

| Source | Your rule would give | Actually | Evidence |
|---|---|---|---|
| Smed `smed_20140614` | genes (a hub's own source) | **transcripts** | `SMED30013688` is `feature_type` transcript in organism.sqlite; this hub has no separate gene source |
| Nvec `jgi_nemve1_v1` | transcripts (non-hub gene set) | **other** | several names per JGI model: GenBank protein accessions (`EDO…`, ~19k), JGI protein ids (`jgi|…`, `JGI_…`), model names (`v1g…`, `e_gw…`, `fgenesh…`, `estExt…`, `NEMVEDRAFT…`). At a /2 rebuild these look like aliases of one primary id per model. |

So please make the rule "a hub's own source = genes **unless the ids are transcripts in
organism.sqlite**" (check the feature_type rather than assume), or rely on the override column.

## Three Smed sources configured on web with 0 rows in the shipped file
`SmedSxl_ww_GDAG01.fsa_nt`, `SMU`, `ncbi_smed_ests`. Are they gone for good (web drops their labels) or
missing from this build? `SMU` matters: it is in your conf (`SMU_TO_DD4`).
Every source that IS in a shipped file has a web label (checked all 10 files, `map` + `alias`).

## Display fields stay web-side
Groups (`site`, `tx`, `array`...), the outside links (`url`, `about`) and `always_show` are not in the
TSV on purpose: they move to simrbase's site data when web deletes the site_config block.
