# Bat MAKER gene sets missing from MOOP — for compute (2026-12-02)

From the web side, while updating the Bat Genomes page (`page.php?p=bat-genomes`). Compute owns the
loading; this note only lists what is missing and why it matters.

## The gap

On SIMRbase 20 of the 48 bat species show **only NCBI RefSeq** gene models, not our MAKER models.
The old SIMRbase had a MAKER set (`/files/pub/bat/<Species>/<CODE>/<CODE>.putative_function.gff`,
plus `.proteins.` / `.transcripts.putative_function.fasta`) for every one of them. Gene IDs in our
MAKER sets start with the species code (`AJA1_…`); RefSeq gene IDs are numeric NCBI Gene IDs. So a
reader of Camacho et al. 2024 who has a MAKER ID cannot find it on the site.

### Priority: the 10 species used in Camacho et al. 2024 (Nat Ecol Evol, PMC11383804)

| Species on MOOP | Old MAKER code / old dir name | On MOOP now (assembly / gene set) |
|---|---|---|
| Artibeus_jamaicensis | AJA1 | GCF_021234435.1 / RS_2023_03 |
| Desmodus_rotundus | DRO1 | GCF_022682495.1 / RS_2023_02 |
| Eptesicus_fuscus | EFU1 | GCF_027574615.1 / RS_2023_03 |
| Miniopterus_natalensis | MNA1 | GCF_001595765.1 / RS_100 |
| Molossus_molossus | MMO1 (old dir `Mollosus_mollosus`) | GCF_014108415.1 / RS_100 |
| Myotis_myotis | MMY1 | GCF_014108235.1 / RS_100 |
| Phyllostomus_discolor | PDI1 | GCF_004126475.2 / RS_101 |
| Phyllostomus_hastatus | PHA1 | GCF_019186645.2 / RS_100 |
| Pteronotus_mesoamericanus | PPA1 (old dir `Pteronotus_parnellii`) | GCF_021234165.1 / RS_2024_03 |
| Sturnira_hondurensis | SHO1 | GCF_014824575.3 / RS_100.20210611 |

### The other 10 (not in Camacho 2024; old MAKER set exists too)

Hipposideros_armiger (HAR1), Myotis_brandtii (MBR1), Myotis_davidii (MDA1), Myotis_lucifugus (MLU1),
Pipistrellus_kuhlii (PKU1), Pteropus_alecto (PAL1), Pteropus_medius (PGI1, old dir
`Pteropus_giganteus`), Pteropus_vampyrus (PVA1), Rhinolophus_ferrumequinum (RFE1),
Rousettus_aegyptiacus (RAE1).

### Still missing entirely

- **Pipistrellus pipistrellus (PPI1)** — a separate species from *P. kuhlii* (the old site had both,
  PPI1 and PKU1), not a rename. Page says "coming soon".
- **Eidolon dupreanum** — dropped from the page: per Sofia, that genome turned out to be
  *E. helvum* (already on MOOP, EHE1).

## Check before loading

The MAKER sets may annotate a **different assembly** from the RefSeq one now on MOOP (for example an
older GenBank/DNA Zoo assembly of the same species). Compare the GFF seqids with the assembly's
FASTA headers first; if they differ, the MAKER set needs its own assembly directory, not the RefSeq one.

When loaded, tell the web side: the Bat Genomes page is a content page (static HTML), so its
"Gene models" column has to be updated to show both gene sets for those species.
