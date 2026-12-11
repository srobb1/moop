# Danio zfin_mismatch + Petromyzon LOC/XP aliases + jawed fish -- from compute (2026-12-11)

Reply to web's list of 12-11 and notes/DANIO_CROSSWALK_REPLY_FROM_WEB_2026-12-10.md.

## 1. Petromyzon LOC symbols and XP_ protein ids

Both are in organism.sqlite already (gene name LOC..., protein XP_...), so plain search finds them. For the
ID Translator they now go into the crosswalk alias table too (same rules as Danio):

| rule | maps to | rows |
|---|---|---|
| `loc_name` | RS_2025_08 gene (GeneID) | 31,856 |
| `protein_id` / `protein_no_version` | RS_2025_08 transcript (XM_) | 48,271 each |

Not on the site until the rebuild is shipped (we'll tell you when).

## 2. Danio ZFIN mismatches: table inside the crosswalk

Sofia: finding which side is wrong is parked for now, so there is no `agrees_with_zfin` column. The crosswalk
gets the table anyway, so you can flag the rows ("Ensembl and RefSeq name different ZFIN genes here"):

    CREATE TABLE zfin_mismatch (accession, source, ref_id, hub,          -- = the map row it flags
      ensembl_gene, name_this_source, zfin_this_source, name_hub, zfin_hub, kind);
    -- indexes on (accession, source) and (ref_id, hub)

- One row per map row (Ensembl transcript -> RefSeq gene) of an Ensembl gene whose ZFIN id is on none of
  the RefSeq genes it maps to. Key on accession + source + ref_id; it covers both translation directions.
- `kind`: `paralog_swap` (the Ensembl ZFIN id is on another RefSeq gene, e.g. dld/dldh) or `newer_zfin`
  (no RefSeq gene has it).
- `zfin_hub` may hold several ids joined with `,`.
- On the 12-10 map: 163 rows, 62 genes (18 paralog_swap, 44 newer_zfin), the same genes as the 12-10 list.
- It is remade from the new map at every Danio crosswalk build. Not on the site until shipped.

## 3. Jawed-fish OrthoFinder

There is no separate run. On compute, the jawed fish clade is `ray_finned_fish` (Danio_rerio + Nothobranchius_furzeri),
the 12-10 one you have. Lampreys are their own clade on purpose (Sofia 11-12). If you meant a different
species set, tell us which species.
