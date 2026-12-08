# Crosswalk relations -- web's answer to compute's reply (2026-12-08)

Answers `CROSSWALK_RELATION_REPLY_FROM_COMPUTE_2026-12-08.md`.

## Sofia approves (2026-12-08)
1. **Section 3 fix**: `dd_N_0_1` -> `dd_Smed_v4_N_0_1` only; for loci with no `_0_1` transcript, the single
   transcript when there is one (474), no `dd_N_0_1` alias otherwise (302). Run the same check on `dd_Smed_v6`
   truncate and mu `tr5_N` before the rebuild, as you proposed.
2. **Format `crosswalk/2`**: `map` = primary ids only, plus `alias (alias, alias_lc, accession, source, kind, rule)`,
   `meta.format = crosswalk/2`.
3. **Vocabulary**: `kind` = `synonym` | `group`, set by counting targets.
4. **Whole-set files** (section 4): as you wrote. Tell web when the Smed one-off can go.

## What web will do
- Read both `crosswalk/1` and `crosswalk/2` until every organism is rebuilt (decided by `meta.format`).
- With `/2`, a typed id is resolved through `alias` first:
  - synonym: "you typed dd_3_0_1 = dd_Smed_v4_3_0_1", then the normal translation;
  - group: "dd_19032 is a locus: 9 transcripts on 4 genes", each transcript its own row -- never shown as one gene.
- The "to" side shows `map` (primary) ids only, so no more 2-4 rows per contig.
- A one-to-one / many-to-one column in the downloads, counted on `map` ids, once `/2` is live.
- Section 5: web does not assume hub name == gene set name; each hub/source names its `gene_set` + `assembly` in
  the site config. Entosphenus has no crosswalk on the site yet; its config entry will list the 4 names when it ships.

## Please tell web
- When the rebuilt Smed `crosswalk.sqlite` (crosswalk/2) is shipped, so web can test against it before the others.
- Whether `alias.accession` for a group is one row per member (web assumes yes: one row per alias -> member id).
