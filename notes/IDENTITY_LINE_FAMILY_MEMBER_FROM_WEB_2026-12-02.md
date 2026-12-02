# Gene naming: 73 identity lines treat a single human gene as a family — for compute (2026-12-02)

From the web side. The naming pipeline is compute's (`config/build_and_load_db/**`); this note only
reports what the loaded data shows. First seen 2026-11-25 (work list Inbox); recounted 2026-12-02 on
the live databases: still **73 lines in 18 organisms**.

## What is wrong

Each of these genes is the co-ortholog of ONE human gene (one HGNC id), but its identity line uses
the gene-family wording and cuts the HGNC name short:

| Lines | Identity line now (before "; by OMA human ortholog") | Should read |
|---|---|---|
| 32 | Co-ortholog of the human genes of the ALDH2: aldehyde dehydrogenase 2 family | Co-ortholog of human ALDH2 |
| 11 | Co-ortholog of the human genes of the MCL1: MCL1 apoptosis regulator, BCL2 family | Co-ortholog of human MCL1 |
| 8 | Co-ortholog of the human genes of the TEF: TEF transcription factor, PAR bZIP family | Co-ortholog of human TEF |
| 6 | Co-ortholog of the human genes of the HLF: HLF transcription factor, PAR bZIP family | Co-ortholog of human HLF |
| 6 | Co-ortholog of the human genes of the PALS2: protein associated with LIN7 2, MAGUK p55 family | Co-ortholog of human PALS2 |
| 6 | Co-ortholog of the human genes of the ARVCF: ARVCF delta catenin family | Co-ortholog of human ARVCF |
| 2 | Co-ortholog of the human genes of the AGR2: anterior gradient 2, protein disulphide isomerase family | Co-ortholog of human AGR2 |
| 2 | Co-ortholog of the human genes of the AGR3: anterior gradient 3, protein disulphide isomerase family | Co-ortholog of human AGR3 |

Examples: zebrafish ENSDARG00000008363.10 (HGNC:6943, MCL1); *Artibeus* 119040455 (HGNC:404, ALDH2);
*Chamaeleo* CCA3g000487000.1 (HGNC:11722, TEF).

Organisms: Danio_rerio 23, Nothobranchius_furzeri 10, Chamaeleo_calyptratus 6, Lasiurus_borealis 4,
Petromyzon_marinus 3, Ptychodera_flava 3, and 2 each in Artibeus_jamaicensis, Bradypodion_ventrale,
Craseonycteris_thonglongyai, Macrotus_californicus, Megaderma_lyra, Micronycteris_hirsuta, Murina_feae,
Notamacropus_eugenii, Nycticeius_humeralis, Phyllostomus_hastatus, Pteropus_rufus,
Rousettus_madagascariensis.

## Likely cause (inferred from the output; the pipeline code was not read)

All eight HGNC approved names end in **"family member"** ("aldehyde dehydrogenase 2 family member").
The pipeline seems to see "family", switch to its gene-family template ("the human genes of the …
family"), paste in "SYMBOL: full name", and drop the word "member". A name that ends in "family member"
is a single gene; only a name that ends in "family" (with no "member") is a family.

## Find them

```sql
SELECT * FROM gene_naming
WHERE kind = 'identity' AND naming_text LIKE 'Co-ortholog of the human genes of the %';
```

## Web side meanwhile

The web copes: the co-ortholog list does not depend on the wording (78ef65bd), and the symbol is read
from either wording. Nothing on the web needs to change when the pipeline is fixed; a rebuild of the
affected organisms is enough. `naming_end_to_end.pl` could get one gene whose HGNC name ends in
"family member", so the fix stays fixed.
