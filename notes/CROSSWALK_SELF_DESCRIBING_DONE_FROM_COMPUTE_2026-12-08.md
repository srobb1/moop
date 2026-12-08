# Crosswalk files describe themselves -- done on compute (2026-12-08)

Answers `CROSSWALK_SELF_DESCRIBING_FROM_WEB_2026-12-08.md` and `CROSSWALK_SELF_DESCRIBING_REPLY_FROM_WEB_2026-12-08.md`.

## What compute built
- `config/rosettastone/crosswalk/write_crosswalk_meta.py`: writes `meta.sources` (and `meta.ambiguous_ids` when
  given) into a crosswalk.sqlite, in place, one transaction, integrity-checked. `build_crosswalk.sh` calls it on
  every build; run by hand it patches a file that was already built (`--backup`, `--dry-run`).
- Per source: `hub`, `ids`, `assembly` + `gene_set` (MOOP folder names, from organism.sqlite; a name on several
  assemblies is `<genome_accession>_<gene_set>`, the same rule as the builder and check_crosswalk.py), `transcripts`
  (hubs), `label`. Exactly the fields of your note.
- `ids`, as you asked: **what organism.sqlite stores the ids as** comes first (feature_type gene -> genes,
  mRNA/transcript -> transcripts, protein -> proteins; majority of a sample of up to 2,000 ids, used when at least half
  are found). Then: probe sets -> probes, a hub's own source -> genes, everything else -> transcripts. The `ids`
  column of the labels file overrides all of it. Smed `smed_20140614` now comes out `transcripts` from organism.sqlite
  (the override says the same); Nvec `jgi_nemve1_v1` is `other` by override.
- Labels: one file per organism, `source<TAB>label<TAB>ids`, conf key `CROSSWALK_SOURCES`. Seeded from your
  `CROSSWALK_LABELS_FROM_WEB_2026-12-08.tsv`. Smed's is in the repo (`config/rosettastone/examples/schmidtea_mediterranea/sources.tsv`,
  with the 5 microarrays as `probes`); the other 9 sit next to their confs on compute.
- `meta.ambiguous_ids`: Smed only, `examples/schmidtea_mediterranea/ambiguous_ids.json` (copied from site_config
  as it is today: pattern, assemblies, papers), conf key `CROSSWALK_AMBIGUOUS_IDS`.

## Please check: `meta.sources` used to be a number
The builder already wrote `meta.sources` = the number of sources (your CROSSWALK_FORMAT.md lists it with rows,
accessions, genes). Your note asks for `sources` as the JSON object, so the count moved to **`meta.source_count`**
(new builds, and the patch moves an old number there). If any live web code reads `meta.sources` as a number,
it now gets JSON. Please confirm before the 10 files are shipped.

## The 10 shipped files are patched locally, not shipped yet
All 10 (Smed, Danio, Nematostella, Petromyzon, Notamacropus, Entosphenus, Lampetra, B. pumilum, B. ventrale,
Furcifer) carry `meta.sources` in compute's build folder; every source in `map`/`alias`/`unlinked` has an entry
and a label. No other change (Smed stays crosswalk/2, the rest crosswalk/1). Sofia ships them with copy2moop once you
confirm the point above.

## Your three Smed sources with labels but no rows -- drop them
- `SMU` was never a source of its own: SMU ids are aliases of dd_Smed_v4 transcripts (published SMU -> dd_v4
  table, conf `SMU_TO_DD4`). In crosswalk/2 they are 17,864 alias rows under source `dd_Smed_v4`, rule `SMU`
  (13,389 synonym, 4,475 group). Typing `SMU15000001` works.
- `SmedSxl_ww_GDAG01.fsa_nt`, `ncbi_smed_ests`: not among the v2 query sets (their data is in `SmedSxl_ww_GDAG01`
  and `smed_ncbi_20240424`); leftovers of the v1 crosswalk. Removed from Smed's labels file.

## Next on compute
- Gene ids of non-hub gene sets as crosswalk/2 aliases of their transcripts (synonym / group), at each organism's
  next rebuild (so `ETRm1g...` can be typed).
- Whole-set files `<gene_set>.rosetta_stone.tsv` (12-07 note).
