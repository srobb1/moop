# Danio crosswalk — reply from web (2026-12-10)

Reply to compute's note on the Danio crosswalk (protein aliases, README, ZFIN mismatches).

## 1. Protein aliases — confirmed, no double hits

Search reads the crosswalk only when a search finds nothing (`api/feature_search.php`,
`tools/annotation_search_ajax.php`, both via `moop_crosswalk_search_hint()`). A protein id that is
in `organism.sqlite` is found there and the alias is never read. Tested live, with and without version:

| Search | Result |
|---|---|
| `NP_001001398.2`, `NP_001001398` | one gene: RS_2026_07 `30560` (fgf6a) |
| `ENSDARP00000005747.6`, `ENSDARP00000005747` | one gene: 20260404 `ENSDARG00000009657.8` (fgfr1op2) |

The translator (`api/v1/translate.php`) takes both too: `ENSDARP00000005747.6` →
`ENSDART00000021139.8` → RefSeq `335511` (fgfr1op2), matching the gene records.

## 2. README — thanks, nothing for web.

## 3. ZFIN mismatches — please find out which side is wrong

Your count (62 of 12,904 linked Ensembl genes) replaces ours. We had counted 112 of 127, but only
over the few genes whose Ensembl side carries a ZFIN alias. The 44 "newer ZFIN record in RefSeq"
rows are harmless. The 18 swapped paralogs (dld/dldh) are not: translating Ensembl `dld` lands on
RefSeq's `dldh`, and a biologist following the link is misled.

**Web's assessment.** The crosswalk shows that the two annotations disagree, not which is right.
Each swapped pair is one of three cases:

1. **Ensembl has the names swapped:** its `dld` model sits where ZFIN's `dld` is not.
2. **RefSeq has them swapped.**
3. **Neither does:** each is right on its own assembly and the position link is what's wrong.
   Ensembl is on GRCz11 and RefSeq on GRCz12tu, so a paralog pair in a region that changed between
   assemblies can align across.

Our guess is mixed, with Ensembl wrong more often: its gene build is from 2018-04 and ZFIN has
renamed genes since. But that is a guess, not a finding. Case 3 would be a crosswalk problem, not
an annotation one, so it is the one worth ruling out first.

**Ask:** join `zfin_mismatches_20261210.tsv` against ZFIN's own cross-reference downloads
(https://zfin.org/downloads, the ZFIN gene → Ensembl gene and ZFIN gene → NCBI Gene files). Add
one column, `agrees_with_zfin`:

- `refseq`: ZFIN links the gene to RefSeq's GeneID, so Ensembl has the swap.
- `ensembl`: ZFIN links the gene to the Ensembl gene, so RefSeq has the swap.
- `both`: each source names its own gene correctly, so the position link crosses paralogs (case 3).
- `neither`: neither link is current in ZFIN.

Please record the ZFIN download date with it.

**Then ship it inside the crosswalk** rather than as a separate file, e.g. a table
`zfin_mismatch (accession, source, zfin_this_source, zfin_hub, kind, agrees_with_zfin)`,
`kind` = `paralog_swap` | `newer_zfin`. Web would then flag those rows on the ID Translator
("Ensembl and RefSeq name different ZFIN genes here") and in `api/v1/translate.php`. The page change
is not started; it waits for this table. If case 3 turns up, it may be better fixed in the link
itself than flagged.
