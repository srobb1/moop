# Crosswalk: say how two ids on one gene are related -- from web, for compute (2026-12-08)

## Why
The crosswalk row is (accession, source, ref_id, hub). Nothing says how two ids that reach the same gene are
related, so the Rosetta Stone treats every id on a gene as a separate mapping. Three different relations are mixed:

1. **synonym** -- the same sequence under another spelling.
2. **part_of** -- a probe/oligo/feature that sits on another id of the same source (arrays).
3. **mapped** -- an independent sequence (another assembly) that overlaps the gene. The only real translation.

What visitors get today (Sofia, 12-08: "too confusing"):
- Translating INTO dd_Smed_v4 gives up to 4 rows per real contig; into uc_Smed_v2, be/bo/ka/ox/to/mu, or NCBI, 2.
- Any "ids of source X per gene" count is inflated, so no one-to-one / many-to-one column is possible. Web added
  `reference_genes_for_from_id` / `_to_id` columns as a partial answer on 12-08 and removed them the same day.
- This also answers the open question in `ROSETTA_WHOLE_SET_FILES_FROM_WEB_2026-12-07.md` ("primary spelling only").

Example, actin `h1SMcG0009632` (live crosswalk.sqlite, built 2026-11-19):

| source | ids on the gene | relation |
|---|---|---|
| dd_Smed_v4 | `dd_Smed_v4_3_0_1`, `dd_3_0_1`, `dd_3`, `SMU15017601` | one contig, 4 names (or is `dd_3` gene-level?) |
| be_Smed_v2 | `be_Smed_v2_isotig05429`, `isotig05429` | synonym |
| GPL14150 | `SMED_00079_V2`, `SMED_00079_V2_1`, `SMED_00079_V2_1r` | gene model + probes (part_of) |
| GPL10652 | `Contig1138_SE3`, `Contig1138_SE3__32`, `__379`, ... | contig + probes (part_of) |
| GPL15192 | `Contig1138`, `Contig1138_704_742`, ... | contig + oligos (part_of) |
| dd_Smes_v2 | `SMEST051670001.1` | mapped |

## Name patterns seen per source (Smed, web scan of the live file 12-08; counts = distinct ids)
Synonym-looking pairs (same count on both sides):
- be_Smed_v2 `be_Smed_v2_isotigN` / `isotigN` (5,913), also `CUFF.*` (3,913) and `contigN` (64)
- bo_Smed_v1 `bo_Smed_v1_giN` / `giN` (11,375)
- ka_Smed_v1 `ka_Smed_v1_GCZZ…` / `GCZZ…` (16,282)
- ox_Smed_v2 `ox_Smed_v2_N` / `OX_Smed_1.0.N` (13,994)
- to_Smed_v2 `to_Smed_v2_BPKGN` / `BPKGN` (8,252)
- uc_Smed_v2 `uc_Smed_v2_ContigN` / `ContigN` (25,578)
- smed_ncbi_20240424 unversioned / versioned (`EG403681` / `EG403681.1`, every accession prefix)
- dd_Smed_v4 `dd_Smed_v4_N_x_y` (22,325) / `dd_N_x_y` (15,756) / `dd_N` (15,756) / `SMUN` (14,704)

Not clear from names -- please say:
- mu_Smed_v1 `mu_Smed_v1_N_x_y` (10,398) vs `trN_M` (7,581): synonym, or gene vs transcript?
- dd_Smed_v4 `dd_N` vs `dd_N_x_y`: synonym or gene vs transcript? And `SMU…`: an old name for the same contig?
- dd_Smed_v4 has 22,325 full names but only 15,756 short ones: do the other ~6,500 have no short form?

Part_of (probes on a contig / gene model): GPL10652 (`…_SE3__N`, `…_WUSTL__N`, plate ids `PL…__N`, `H_…__N`),
GPL14150 and GPL14150_gene_models (`_V2_1`, `_V2_1r`), GPL15192 / GPL15193 (`ContigN_start_end`).

## The ask
One more column in the mapping files (and in crosswalk.sqlite's `map`), filled by RosettaStone:

    relation    mapped | synonym_of:<preferred id> | part_of:<id>

- `preferred id` = the spelling to show (the source's own primary name, e.g. `dd_Smed_v4_3_0_1`, `uc_Smed_v2_Contig1`).
  The preferred row itself is `mapped`.
- `part_of:<id>` names the contig / gene model the probe sits on (same source).
- A gene-level id over transcript-level ids (if that is what `dd_N` / `trN_M` are): `part_of` the other way round
  would be wrong; say so and we add `gene_of:<id>` or similar. Your call on the vocabulary -- tell web.
- If simpler: keep `map` as is and add a table `alias (accession, source, preferred, relation)`; web adapts either way.
- Bump `meta.format` (`crosswalk/2`) so web can tell which file it has.

## What web does with it (after your rebuild; nothing changes on the site before)
- "to" side shows preferred ids only; probes listed under their contig, not as extra rows.
- "from" side accepts any spelling and says "you typed dd_3_0_1 = dd_Smed_v4_3_0_1".
- A one-to-one / many-to-one column in the downloads, counted on preferred ids.
- The whole-set files (12-07 note) can then carry preferred ids only.

Please answer in a note: vocabulary OK? The three unclear cases above? When is a rebuild possible?
