# Repo split plan -- from compute (2026-12-07, VERSION 2)

Version 2 replaces version 1 of this file (git history has v1). It folds in web's reply
(REPO_SPLIT_PLAN_FROM_WEB_2026-12-07.md) and Sofia's decisions. Compute's answers: REPO_SPLIT_REPLY_FROM_COMPUTE_2026-12-07.md.

---


## Goal
Split srobb1/moop (website + compute pipeline + tools, PUBLIC) into repos in the **MOOPGDB** org:

| Repo | Contents | Visibility |
|---|---|---|
| **moop** | the website (keeps its name) | public |
| moop-pipeline | config/build_and_load_db, chromatin, track_sheets, synteny | public |
| moop-expression | config/expression | public |
| moop-oma | config/oma + our OMA run scripts | public |
| moop-orthofinder | config/orthofinder + build_clade_homologs.py | public |
| moop-rosettastone | config/rosettastone | public |
| moop-orgdb | config/orgdb | public |
| moop-notes | hand-offs between web and compute, private plans, CLAUDE_SITE.md | **PRIVATE** |

Compute production runs from versioned checkouts: /n/sci/SCI-004223-SBGENOMES/repos/<repo>/<version>/ + a `current`
symlink (read-only; edits in dev clones, then tag, then release). The website is not checked out there.
srobb1/moop becomes PRIVATE and is KEPT (not deleted, not archived), so its full history stays readable (Sofia 12-07).

## Order (Sofia 12-07: the live sites -- cuttingclass, planosphere, simrbase -- never move under us)

### Phase 1 -- compute creates its repos (srobb1/moop is only READ)
1. Fresh FULL clone of srobb1/moop in dev (the current clone is partial, blob:none, with a missing commit c961ed68).
2. `git filter-repo` per repo, history kept (table "What goes where"). Fix the cross-links and hard paths (sections below).
3. Each repo gets README, LICENSE and CI:
   - all: bash -n, python -m py_compile, perl -c;
   - moop-pipeline: the Perl jobs now in moop's ci.yml (~lines 175-239): perl -c over build_and_load_db,
     tests/check_perl_file_scope.pl (the Perl file-scope trap), tests/naming_end_to_end.pl;
   - moop-expression: the 3 tests in tests/ (draft_expression_metadata, count_expression, check_expression_bundle);
   - moop-pipeline: the FTS copy check (section FTS).
4. Secrets scan over the full history of every new repo before it is pushed.
5. Sofia creates the empty MOOPGDB repos (moop-notes PRIVATE); push; tag v1.0.0.
6. **FREEZE:** from here on compute edits ONLY the new repos; web does not touch config/* in srobb1/moop until the commit
   that deletes it. The two copies cannot drift.
7. **Production switch (moved earlier):** release v1.0.0 of each repo into repos/<repo>/v1.0.0 + current, settings into
   repos/settings/<repo>/, and point every production script, sbatch file, alias and config at repos/*/current.
   Then compute CONFIRMS to web: no production run reads config/<tool> from srobb1/moop any more (web §7 item 2).
   The data move (moop -> SBGENOMES/moop, comparative_annotations/, orgdb/) can happen together with this or after.

### Phase 2 -- web removes the code from srobb1/moop in normal commits (web; each one tested, revertible)
a. build_fts_index.sql gets moop's own copy (scripts/sql/); scripts/rebuild_fts_indexes.sh reads it.
b. Cited notes move to docs/plans/ and docs/; code comments rewritten; THIRD_PARTY_LICENSES.md -> repo root;
   notes/bench/ -> scripts/bench/.
c. General public docs/ pages for the 4 security plans; the originals go private.
d. CI: remove the Perl jobs from ci.yml ONLY after they run in moop-pipeline / moop-expression CI.
e. Delete config/{build_and_load_db,chromatin,track_sheets,synteny,expression,oma,orthofinder,rosettastone}
   (only after compute's confirmation in phase 1 step 7).
f. Delete the rest of notes/ once moop-notes holds it; trim CLAUDE.md (host-specific parts -> private CLAUDE_SITE.md).
The sites run some days in this final layout before phase 3.

### Phase 3 -- clean history (Sofia + web)
MOOPGDB/moop from a filtered FULL clone (`git filter-repo --invert-paths` for notes/, the 8 tool dirs, private plans).
**Proof:** `git rev-parse HEAD^{tree}` of the filtered repo == that of srobb1/moop, else stop. Secrets scan over the
filtered history; anything found in the OLD history must be rotated (srobb1/moop was public). Freeze pushes to
srobb1/moop until the switch.

### Phase 4 -- switch each site (cuttingclass first, simrbase last), then srobb1/moop -> private
`git remote set-url` + `git reset --keep origin/main`, rollback point saved first (web note §0c). Compute re-clones its
read-only moop clone from MOOPGDB/moop. Web fixes the 11 github.com/srobb1/moop links (footer, about, help, CITATION.cff).
Sofia then makes the production release of moop.

## What goes where

| New repo | From srobb1/moop | Also bring in (NOT in git today) |
|---|---|---|
| moop-pipeline | config/build_and_load_db (109), config/chromatin (3), config/track_sheets (4), config/synteny (8) | - |
| moop-expression | config/expression (28: make_bundle.sh, count/draft/check scripts, tests/, realign/ per-study scripts) | - |
| moop-oma | config/oma (11) | from OMA_TEMPLATE_RUNS/<template>/OMA.2.7.0: oma-part1.sh, oma-part2.n68.sh, oma-part3.sh, mapGO/get_OMA_GO_terms.sh, parameters.drw (our edits; the rest of OMA.2.7.0 is the OMA download) |
| moop-orthofinder | config/orthofinder (7) + config/build_and_load_db/scripts/build_clade_homologs.py | - |
| moop-rosettastone | config/rosettastone (21) | moop/rosettastone/chameleon_aliases/make_old_id_aliases.py |
| moop-orgdb | - | config/orgdb/* (never committed; includes the 12-07 SIGPIPE fix in make_orgdb.sh) |
| moop-notes | notes/ groups (3) below + the 4 security plans + CLAUDE_SITE.md + docs/CLAUDE_HISTORY.md stories | - |

FastOMA code is gone from the repo (removed 11-12); fastoma_v2/ in dev still has the software + runs.

## Cross-links to cut

Tools -> pipeline:
1. moop-oma: make_oma_db_files.pl calls `$RealBin/../build_and_load_db/analysis_parsers/find_reference_genome.pl`
   (also used by process_one_geneset.sh). Fix: oma.conf `MOOP_PIPELINE=` -> repos/moop-pipeline/current.
2. moop-orthofinder: run_orthofinder.sh calls `$HERE/../build_and_load_db/scripts/build_clade_homologs.py`.
   Fix: build_clade_homologs.py moves into moop-orthofinder (used only there; spec = moop docs/CLADE_HOMOLOGS_FORMAT.md).
3. moop-rosettastone: self-contained. Hard path only in examples/schmidtea_mediterranea/rosettastone.conf.
4. moop-orgdb: self-contained. Hard paths in run_all_orgdb.sbatch (HERE=, DATA_ROOT=) -> own dir + settings file.

Pipeline -> tools:
5. OMA runs, crosswalks, clades: data only (OMA_BASE, data/<Org>/crosswalk.sqlite, data/.clades/). No code link.
   The OMA parsers (parse_OMA_*.pl, OmaHogOrthologs.pm) stay in the pipeline: they write MOOP's own files.
6. copy2moop_v2.sh runs `$SCRIPT_DIR/../../expression/check_expression_bundle.pl`. Fix: setting EXPRESSION_CHECKER
   -> repos/moop-expression/current. Hard paths in 4 realign/ per-study scripts.

Web <-> compute:
7. **Run-time link: build_fts_index.sql** (see FTS below).
8. Comment-only links (web rewrites them to MOOPGDB URLs): lib/functions_display.php:781, lib/functions_json.php:302,
   lib/parent_functions.php:43, lib/annotation_scores.php:33, tools/pages/help/gene-names.php:10.
9. Formats the web defines and the tools write stay in moop docs/: CROSSWALK_FORMAT, CLADE_HOMOLOGS_FORMAT,
   EXPRESSION_BUNDLE_SPEC, EXPRESSION_SINGLE_CELL_SPEC, ASSEMBLY_STATS_SPEC, BUSCO_GENE_SET_SPEC.

## FTS search index (agreed 12-07)
- Every MOOP build runs build_fts_index.sql (moop_process_genome_data_v2.sbatch, then VACUUM), so each shipped
  organism.sqlite carries its index. Web's scripts/rebuild_fts_indexes.sh only re-indexes all organisms in place on the
  server when the index format changes.
- **moop owns the SQL** (the PHP search must match it exactly). moop-pipeline keeps an exact copy.
- **Build-time check (web's point 1):** before a build, the pipeline compares its copy with moop's current
  build_fts_index.sql (raw file from MOOPGDB/moop on GitHub; compute nodes reach GitHub, tested 12-07) and STOPS if they
  differ, so a reship can never silently undo a web index change. If GitHub cannot be reached the build stops with a
  clear message; FTS_CHECK=0 overrides on purpose. The CI check stays as well.
- **Format stamp (web's point 2):** build_fts_index.sql sets `PRAGMA user_version = N`. Web reads it later and reports
  an organism with an old index on the admin dashboard. Only the stamp goes into the SQL before the split; the web check
  can come after.

## Expression bundle format (agreed 12-07)
Spec stays in moop docs/. experiment.json gets `"format": "expression_bundle/1"` (web: safe now; no key = /1; unknown
major version is logged + shown to admins). The checker in moop-expression states the version it checks and links to
the spec at that version. EXPRESSION_METHODS -> moop-expression docs/.

## Notes (sorted by web 12-07; compute agrees with the compute-side groups)
Rule: a note stays in moop only if moop code or docs cite it.
1. -> moop docs/plans/ (cited web plans; done ones too, so comments still resolve): CUTTINGCLASS, SPATIAL_ATLAS,
   MOOP_INDEXES, MOVE_SITE_TO_OWN_ADDRESS, SYSTEM_MONITOR, GENE_PAGE_TRACK_IMAGE, ASSEMBLY_WITHOUT_GENE_SET, RETIRE_DATA,
   EXPRESSION_COUNT_TABLES, QUERY_PERFORMANCE, SEARCH_COST_MODEL, SEARCH_FEATURE_LEVEL_DECISION, ADMIN_UI_FOLLOWUPS,
   GFF_FASTA_ID_ALIGNMENT, KEGG_GENE_PAGE, NAMING_STATEMENTS_ON_SITE, SYNTENY, AGENT_ACCESS_AUDIT, EMAIL_ALERTS,
   ERROR_LOG_IMPROVEMENTS, KEGG_PATHWAY, USER_PAGE_HELP_AUDIT; 6 cited archive plans -> docs/plans/archive/.
   Security plans (cited, going PRIVATE, replaced by general docs/ pages): BOT_PROTECTION, PERMISSIONS, CAPACITY_TEST, TRACKS_PROXY.
2. Specs -> moop docs/ (list above). Methods: EXPRESSION_METHODS -> moop-expression docs/; GENE_NAMING_METHODS,
   NAMING_DECISION_TREE (+ .svg), NAMING_PATHWAYS, NAMING_QUICK_REFERENCE, NAMING_V2_PLAN, LIFTOVER_GENESET_CRITERIA
   -> moop-pipeline docs/.
3. -> moop-notes: every *_FROM_WEB_* / *_FROM_COMPUTE_*, SITE_WORK_LIST, CURATED_IDS_MISSING_FROM_ALL_FASTAS (.md+.tsv),
   DAVIES_2017_SRA_RUNS.tsv, BAT_MAKER_GENE_SETS_FOR_COMPUTE, NAMES_TO_CURATE, TRACK_SHEET_REVIEW, EXPRESSION_ALL_SHEETS_PLAN,
   EXPRESSION_ANALYSIS_PLAN, uncited web ideas, the other 29 archive/ files.
Public, not private: THIRD_PARTY_LICENSES.md (license notice) -> repo root; notes/bench/ -> scripts/bench/.

moop-notes layout: to_web/, to_compute/, archive/, README.md (naming rule + how to hand off), CLAUDE_SITE.md.
Both sides clone it fully and `git pull` at the start of a session.
Compute also keeps a FULL read-only clone of moop in dev/smr_dev/repos/moop (pull before reading, never edit).

## Public repo facts (12-07)
- srobb1/moop is public. Current tree scan: no real secrets (only placeholders). History scan: phase 1 step 4 / phase 3.
- docs/SELINUX_AND_HARDENING.md and docs/JBrowse2/technical/SECURITY.md: only example private ranges -> stay public.
- CLAUDE.md stays public; host-specific paragraphs -> private CLAUDE_SITE.md in moop-notes, pulled in by one import line
  (test first what happens when the import target is missing).

## Settings files (git-ignored, site-specific)
oma.conf, orthofinder.conf, the *_moop.conf RosettaStone configs (now in moop/rosettastone/), OrgDb paths, EXPRESSION_CHECKER,
MOOP_PIPELINE -> /n/sci/SCI-004223-SBGENOMES/repos/settings/<repo>/ (outside the versioned checkouts).

## Hard-coded dev/smr_dev paths to fix
moop-pipeline: paths.sh defaults (REFERENCE_DATA, OMA_BASE) + 8 files in config/build_and_load_db/scripts, 1 track_sheets,
1 chromatin. moop-expression: 9 in realign/. moop-oma: 2. moop-rosettastone: 1 (example). moop-orgdb: run_all_orgdb.sbatch.
Untracked: ~144 configs/sbatch files outside the repo, 4 absolute symlinks (v2/scripts, rosettastone/{scripts,crosswalk,
run_pipeline.sh,submit_slurm.sh}), 3 .bashrc aliases (oc, MBL, MOOP).

## Target data layout (after the production switch)
```
/n/sci/SCI-004223-SBGENOMES/
  repos/        pipeline_v1/ pipeline_v2/ (annotation pipeline) + moop-*/<version>/ + current, settings/
  moop/         build_and_load_db, db_canonical, reference DBs, closest_species, ...
  comparative_annotations/
    oma/<Org>/<asm>/<gene set>/    keepers only (Output, mapGO, DB, params); moved run by run with the OMA cleanup
    orthofinder/<clade>/
    crosswalk/<Org>/
  orgdb/<Org>/<asm>/<gene set>/
```
