# Assembly names -- from web, for compute + Sofia (2026-12-07)

Several species have more than one assembly, and nothing in the site label tells a visitor how they differ
(sex, haplotype, isolate). The label is `genome_name (accession)`, from `genome.genome_name` in organism.sqlite.
That value is set by `genome-name:` in each gene set's metadata.yaml (GenomeName.pm).

**How to apply (agreed 12-07):** Sofia sets `genome-name:` in the datastore metadata.yaml (EVERY gene set of the
assembly). Compute patches organism.sqlite in place (patch_genome_names.pl, no rebuild). Sofia ships. Web does nothing:
the organism cache refreshes by itself. Links and folders use the accession, so nothing breaks.

Style: NCBI's (or the depositor's) name first, so it can still be matched to NCBI and papers, then one plain word.
No brackets: the site adds "(accession)" itself.

| Organism | Assembly (accession / folder) | genome-name now | genome-name NEW | Evidence |
|---|---|---|---|---|
| Entosphenus_tridentatus | GCA_014621495.2 | ETRf_v1 | `ETRf_v1 female` | BioSample SAMN14476405 sex=female; chromosome level |
| Entosphenus_tridentatus | GCA_014656915.2 | ETRm_v1 | `ETRm_v1 male` | BioSample SAMN14452420 sex=male; scaffold level |
| Petromyzon_marinus | GCF_010993605.1 | kPetMar1.pri | `kPetMar1.pri male` | SAMN12629506 sex=male (sperm) |
| Petromyzon_marinus | GCF_048934315.1 | UKy_Petmar_22M1.pri1.0 | `UKy_Petmar_22M1.pri1.0 male` | SAMN46926778 sex=male (testes), isolate PM22_M1 |
| Schmidtea_mediterranea | GCA_057920485.1 | schMedA2h1 | `schMedA2h1 haplotype 1` | NCBI links it with GCA_057920495.1 as haplotype_1 |
| Schmidtea_mediterranea | GCA_057920495.1 | schMedA2h2 | `schMedA2h2 haplotype 2` | NCBI: haplotype_2 |
| Schmidtea_mediterranea | schMedS3h1 | (empty) | `schMedS3h1 haplotype 1` | same naming pattern (not at NCBI) |
| Schmidtea_mediterranea | schMedS3h2 | (empty) | `schMedS3h2 haplotype 2` | same |
| Notamacropus_eugenii | Tammar_Female_v7_Final_Haploid_plus_Y | (empty) | `Tammar T2T v7 female haploid + Y` | 9 sequences (chr1-7, X, Y); no MT or rRNA (Sofia 12-07: name kept to this) |
| Notamacropus_eugenii | T2T_SIMR_ANNOT | (empty) | `Tammar T2T v7` | Short name, it has everything (Sofia 12-07): same chromosomes (identical N50, +24 kb) plus MT and rRNA = 11 sequences. Gene set T2T_SIMR_ANNOT_geneset vs T2T_helixer on the other. |
| Romankenkius_sp | Romankenkius_au23-003 | ro03.kc1.ref | `ro03.kc1.ref isolate au23-003` | folder name = isolate (Sofia confirmed 12-07) |
| Romankenkius_sp | Romankenkius_au23-39 | ro39.kc1.ref | `ro39.kc1.ref isolate au23-39` | folder name = isolate (Sofia confirmed 12-07) |
| Phagocata_morgani | pmor_cc.ref | (empty) | `pmor_cc.ref isolate cuttingclass` | Trinity transcriptome (TRINITY_DN... ids). Sofia 12-07: "cc" = cuttingclass |
| Phagocata_morgani | pmor.kc3.ref | (empty) | `pmor.kc3.ref isolate 3` | kc3 transcriptome. Sofia 12-07: isolate 3 for now |

Not changed: Danio_rerio (GRCz11 / GRCz12tu are well known), Nematostella_vectensis (Nvec200 / jaNemVect1.1).

Side findings from the same NCBI check (no action asked yet):
- Desmodus_rotundus GCF_022682495.1 and Sturnira_hondurensis GCF_014824575.3 are no longer NCBI's current versions
  (.2 and .4 are). Worth checking whether the new versions change the sequence or only the annotation.
- Lasiurus_cinereus GCA_011751095.1 is labelled "alternate-pseudohaplotype" at NCBI. Its principal assembly
  (GCA_011751065.5) is now marked "previous", and ours is the large one (2.1 Gb, scaffold N50 34 Mb). Probably fine; noted
  in case someone asks.
- The JBrowse assembly label is "Organism (accession)" and does not use genome_name, so the genome browser will not show
  "female"/"male". Web may change that later (lib/jbrowse, api/jbrowse2/config.php).
