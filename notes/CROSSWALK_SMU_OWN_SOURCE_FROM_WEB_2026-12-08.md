# SMU unigenes as their own source (and NCBI proteins) -- web note for compute (2026-12-08)

## What is wrong
In the shipped Smed crosswalk/2, every SMU id is an alias **under source `dd_Smed_v4`** (rule `SMU`,
25,813 rows: 13,389 synonym + 12,424 group). So the Rosetta Stone page lists, under
"Rink lab, Dresden v4 (PlanMine)":

    SMU15032517, dd_35379, dd_35379_0_1, dd_Smed_v4_35379_0_1

Sofia (2026-12-08): SMU is its own data set -- protein sequences built about 20 years ago, before there
were good gene models -- not names of Dresden v4 transcripts. They are linked to Dresden
v4 through the SMU-to-dd4 table (`SMU_TO_DD4`), and one SMU id can point to up to 55 Dresden
transcripts (SMU15002753), which no name of one transcript would do.

The same shape, smaller: rule `ncbi_prot` / `ncbi_prot_add_dot1` (1,545 x 2) files GenBank **protein**
accessions (AAD28718) as aliases of the nucleotide record (AB548864.1) under `smed_ncbi_20240424`,
"NCBI Nucleotide". A protein accession is not a name of a nucleotide record.

Every other rule is fine: true spellings (`truncate`, `ddv4_rename`, `drop_transcriptome_name`,
`no_version`, `rename`) or published names of the same record (`published_alias` AGAT-1,
`est_names` 14-3-3 / H.1.12c, `no_t3`).

## What SMU is (Sofia, 2026-12-08)
PROTEIN sequences only: similar transcripts were clustered (cd-hit or similar) and each cluster gave one
representative protein. They cannot be aligned to the genome, so the crosswalk reaches them only through
the SMU-to-dd4 table. Through it (shipped file, S3h1): 14,017 SMU reach 1 gene, 527 reach 2-3, 13 reach
4-10, about 3,300 reach none -- a cluster can stand for paralogs or neighbouring models, as expected.
**Answered by Sofia:** `SMU_TO_DD4` is the cluster membership -- each SMU id was made an alias of the
Dresden v4 transcripts used to build that protein. SMU ids were published and used on the old sites for
years, so they MUST keep working: typing one still resolves through these links (nothing about the lookup
changes); only the source they are filed under, and so the line and wording on the page, change.

## Update, same day: SMU HAS nucleotide sequences -- map it directly
`downloads/smedgd/Smed_unigenes_20150217.nt.gz` on simrbase (32,615 records, same ids as the `.aa.gz`) is
the CODING sequence of each SMU protein: SMU15000036 starts ATG AAA TAC ACT TGC... = M K Y T C..., the
first residues of the `.aa` record. The crosswalk compares coding sequence to the genome, so SMU can be
mapped like any other transcript set. That replaces most of the links below:

1. **Map `Smed_unigenes_20150217.nt` as source `SMU`**, `ids: "transcripts"` (CDS), its own `meta.sources`
   entry ("Sánchez Alvarado lab, SMU unigenes", Sofia to add the year).
2. **Remove the SMU alias links completely** (Sofia's decision, 2026-12-08). No rule-`SMU` alias rows,
   not even for SMU ids that do not align: a link that does not map is confusing. An SMU id that does
   not align simply is not in the file (the page says "Not found"). Please report how many that is.
3. **A check worth reporting**: for each SMU, the gene its own alignment reaches vs the genes its cluster
   links reach. Where they differ, the cluster merged different genes -- the ids old papers may have
   pointed at the wrong gene with. Counts are enough (same / different / no direct hit).

Web is ready for a mapped SMU source: tested 2026-12-08 on a scratch copy.

## What we asked first (superseded by the update above where they differ)
1. **SMU: its own source, `SMU`.** In `alias`, `source = 'SMU'` for the rule-SMU rows (the `accession`
   stays the Dresden v4 id it points to; `kind` stays synonym/group by counting targets). Add `SMU` to
   `meta.sources`: `{"ids": "proteins", "label": "Sánchez Alvarado lab, SMU proteins (one per cluster of similar transcripts)"}`
   -- Sofia may shorten it and add the year.
2. **NCBI proteins: their own source**, e.g. `smed_ncbi_protein_20240424`, label
   "NCBI Protein, S. mediterranea (2024-04-24)", `ids: "proteins"` -- unless Sofia prefers to leave them.
3. No change to the format: still crosswalk/2, same columns. `meta.sources` must list the new source(s),
   as for any alias-only source.

## What web does (no need to wait for it)
- The page already groups ids by their alias `source`, so SMU gets its own line and its own checkbox,
  from its `meta.sources` label.
- Wording: an alias whose source differs from the id it points to is reported as **linked**, not as
  another name: "SMU15032517 is linked to dd_Smed_v4_35379_0_1 (Dresden v4)". An alias in the same
  source stays "another name for the same ID". Derived from the data; no new `kind` needed.
- Already changed today: the download's note says "another name" (spellings, gene names, clone names),
  never "another spelling".
