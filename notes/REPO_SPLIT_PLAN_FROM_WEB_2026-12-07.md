# Repo split -- reply from web (2026-12-07)

Answer to `REPO_SPLIT_PLAN_FROM_COMPUTE_2026-12-07.md`. Read with it.

## 0. Sofia's decision (12-07, web side): a different ORDER, so the live sites never move under us

Sofia is worried about the 3 live sites on the web host (cuttingclass, planosphere, and moop = simrbase).
She changed the order. **Web agrees with it and recommends it:** the history rewrite never touches a live site.

1. **Compute creates its own repos** (moop-pipeline, moop-expression, moop-oma, moop-orthofinder,
   moop-rosettastone, moop-orgdb) from a fresh full clone of srobb1/moop, with history. It only READS
   srobb1/moop and changes nothing in it. The sites are not affected.
2. **Web deletes that code from srobb1/moop in normal commits**, keeps what the sites need, and moves the
   notes the code cites into docs/. Each commit runs the 5 test suites, goes through `update_sites.sh`, and is
   checked against real URLs. Each one can be undone with `git revert`. The sites then run for some days
   in the final file layout BEFORE any history is touched.
3. **Clean history:** Sofia makes MOOPGDB/moop from a filtered copy of srobb1/moop (see §0b).
4. **Switch the remote URL** on each site (see §0c). No files change on disk.
5. **srobb1/moop becomes PRIVATE and is kept, not deleted** (Sofia 12-07), so the full history (notes,
   tools, everything) can still be read. No need to archive it.

### 0a. Phase 2 commits (web, in this order)
- a. `build_fts_index.sql` gets a copy in moop (`scripts/sql/`) and `scripts/rebuild_fts_indexes.sh:31` reads that copy.
  **This is the only RUN-TIME link from web code into the leaving dirs** (ask 6). The search reads that index, so moop
  owns the file. The pipeline copy points back to it, or stays an exact copy that the pipeline CI compares with moop's.
- b. Notes cited by web code move to `docs/plans/` and `docs/` (sorting in §3). Code comments are rewritten to the new
  paths. `THIRD_PARTY_LICENSES.md` moves to the repo root and `notes/bench/` moves to `scripts/bench/` (§2).
- c. Write general public `docs/` pages for the 4 security plans; the originals go private (§4).
- d. **CI:** remove the Perl jobs from `.github/workflows/ci.yml` (lines ~175-239) ONLY AFTER they run in
  moop-pipeline / moop-expression CI (see §1).
- e. Delete `config/{build_and_load_db,chromatin,track_sheets,synteny,expression,oma,orthofinder,rosettastone}`.
  Compute must first confirm that no production run reads these dirs from srobb1/moop any more.
- f. Delete what is left of `notes/` once moop-notes holds it. Update CLAUDE.md (it says "Planning docs live in notes/").

### 0b. Phase 3: clean history, with one proof
- Work in a fresh FULL clone in a scratch dir, never in a site checkout.
- `git filter-repo --invert-paths` for `notes/`, the 8 tool dirs, and any private plan that ever lived outside notes/.
- **Proof:** `git rev-parse HEAD^{tree}` in the filtered repo must EQUAL `git rev-parse HEAD^{tree}` in srobb1/moop.
  The same tree hash means every tracked file is byte-identical, so the switch changes nothing on disk.
  If the two hashes differ, stop.
- Secrets scan over the full filtered history before pushing. Remember that srobb1/moop has been public all
  along, so anything a scan finds in the OLD history must be rotated. Filtering it out is not enough.
- **Freeze:** nobody pushes to srobb1/moop between this step and the switch. If someone does, redo 0b.

### 0c. Phase 4: switch each site (cuttingclass first, simrbase last)
```
cd /var/www/html/<site>
git rev-parse HEAD > ~/moop_switch_<site>_old_head.txt     # rollback point
git remote set-url origin git@github.com:MOOPGDB/moop.git
git fetch origin
git reset --keep origin/main      # --keep refuses if it would overwrite anything local
git status --short                # must be empty
git config core.hooksPath         # must still say .githooks (stored in .git/config, kept)
```
Untracked data is never touched: `organisms/`, `config_editable.json`, `secrets.php`, `vendor/` and caches.
Then open a gene page, a .css file and an admin page over a real URL.
**Rollback:** `git remote set-url origin git@github.com:srobb1/moop.git; git fetch; git reset --keep $(cat ~/moop_switch_<site>_old_head.txt)`.
After that, add a check to `update_sites.sh` that refuses a site whose origin is still srobb1/moop.
Compute re-clones its read-only moop copy from MOOPGDB/moop.

The GitHub links commit (§2, item 3) goes in right after the switch, once MOOPGDB/moop exists.

## 1. Corrections to the compute plan
- **CI is NOT PHP/JS only.** `ci.yml` runs `perl -c` over config/build_and_load_db, `check_perl_file_scope.pl`,
  `naming_end_to_end.pl`, and 3 tests in `config/expression/tests/`. These must move to the new repos' CI before
  0a-d removes them, or the guard against the Perl file-scope trap is lost without anyone noticing.
- "How to split" still offers "keep srobb1/moop as moop-web and just delete the moved dirs". Superseded by option B,
  and now by §0. Please remove it.
- Ask 3 keeps "plans cited by web code" in moop, but ask 4 sends 4 of those same plans private. §4 settles this.

## 2. Missing from the compute plan
1. **Run-time link:** `scripts/rebuild_fts_indexes.sh` -> `build_fts_index.sql` (0a-a).
2. **Comment-only links** (fine, rewrite to MOOPGDB URLs): lib/functions_display.php:781, lib/functions_json.php:302,
   lib/parent_functions.php:43, lib/annotation_scores.php:33, tools/pages/help/gene-names.php:10.
3. **`github.com/srobb1/moop` in 11 files.** Visitors see it in the footer default (`site_config.php:155`), about.php,
   help/data-sources.php, help/organism-setup-and-searches.php, help/system-requirements.php, setup.php and admin.php:210.
   It is also the contact URL in `lib/functions_data.php:31`, and it appears in CITATION.cff and README.md. All of
   these 404 for visitors once srobb1/moop is private.
4. **`notes/THIRD_PARTY_LICENSES.md` is a license notice** (cited by lib/blast_results_visualizer.php). It must ship
   with the public code -> repo root. NOT moop-notes.
5. **`notes/bench/`** holds benchmark scripts (cited by lib/gene_set_identity.php and .gitignore) -> `scripts/bench/`.
   `capacity_results/` stays git-ignored.
6. **CLAUDE.md and docs/CLAUDE_HISTORY.md** are public and name this site's layout: where users.json lives, the tracks
   host and port, the host's addresses (some redacted already). Sofia to decide: keep public (they are how agents work
   on the code) or trim the site details into moop-notes. Web suggests: keep the files and move the host-specific
   paragraphs to moop-notes.
7. `docs/function_registry.json` cites notes paths. It is generated, so regenerate it after 0a-b.

## 3. Ask 3: notes/ sorted (web view; compute please confirm the compute-side ones)
Rule: **a note stays in moop only if moop code or docs cite it.** Every other note goes to moop-notes
(private), including uncited web ideas. The count after each name = web files citing it.

**(1) -> moop `docs/plans/`** (web design plans/records cited by code):
CUTTINGCLASS_PLAN 9, SPATIAL_ATLAS_PLAN 9, MOOP_INDEXES_PLAN 7 (decision record), MOVE_SITE_TO_OWN_ADDRESS 7,
SYSTEM_MONITOR_PLAN 7, GENE_PAGE_TRACK_IMAGE_PLAN_2026-12-03 6, ASSEMBLY_WITHOUT_GENE_SET_PLAN 5, RETIRE_DATA_PLAN 5,
EXPRESSION_COUNT_TABLES_PLAN 4, QUERY_PERFORMANCE 4, SEARCH_COST_MODEL_2026-07-31 4, SEARCH_FEATURE_LEVEL_DECISION 3,
ADMIN_UI_FOLLOWUPS 2, GFF_FASTA_ID_ALIGNMENT_PLAN 2, KEGG_GENE_PAGE_PLAN 2, NAMING_STATEMENTS_ON_SITE_PLAN 2,
SYNTENY_PLAN 2, AGENT_ACCESS_AUDIT_2026-11-17 1, EMAIL_ALERTS_PLAN 1, ERROR_LOG_IMPROVEMENTS_PLAN 1,
KEGG_PATHWAY_PLAN_2026-11-13 1, USER_PAGE_HELP_AUDIT 1;
archive/ (cited): RESULTS_TABLE_TOOLBAR_REVIEW, PRIMER_BLAST_TOOL_PLAN, PLANOSPHERE_PAGE_ROSETTA_PLAN,
SHARED_SCOPE_SELECTOR_PLAN, ONTOLOGY_BROWSER_PLAN, GROUP_TAXON_CHECKER_PLAN -> `docs/plans/archive/`.
**Security, cited but going private (§4):** BOT_PROTECTION_PLAN 10, PERMISSIONS_PLAN 9, CAPACITY_TEST_2026-10-23 6, TRACKS_PROXY_PLAN 5.

**(2) Specs and methods:**
- moop `docs/`: EXPRESSION_BUNDLE_SPEC, EXPRESSION_SINGLE_CELL_SPEC, ASSEMBLY_STATS_SPEC, BUSCO_GENE_SET_SPEC.
- moop-expression `docs/`: EXPRESSION_METHODS.
- moop-pipeline `docs/`: GENE_NAMING_METHODS (web cites it in a comment -> rewrite as a MOOPGDB URL), NAMING_DECISION_TREE (+ .svg),
  NAMING_PATHWAYS, NAMING_QUICK_REFERENCE, NAMING_V2_PLAN, LIFTOVER_GENESET_CRITERIA.

**(3) -> moop-notes (private):** every *_FROM_WEB_* / *_FROM_COMPUTE_* (incl. this file and the compute plan),
SITE_WORK_LIST_2026-11-18 (cited only by CLAUDE.md -> update), CURATED_IDS_MISSING_FROM_ALL_FASTAS_2026-11-19 (.md+.tsv),
DAVIES_2017_SRA_RUNS_2026-12-02.tsv, BAT_MAKER_GENE_SETS_FOR_COMPUTE_2026-12-02, NAMES_TO_CURATE, TRACK_SHEET_REVIEW_2026-12-03,
EXPRESSION_ALL_SHEETS_PLAN_2026-12-03, EXPRESSION_ANALYSIS_PLAN; uncited web ideas: COMBO_TRACKS_PLAN, PROTEIN_DOMAIN_VIZ_PLAN,
GO_ENRICHMENT_TOOL_PLAN, JBROWSE_43_OPPORTUNITIES, JBROWSE_UPSTREAM_PLUGIN_IDEA, MOOPMART_FEATURE_IDEAS, SITE_LAYOUT_RENAME_PLAN;
the remaining 29 files in archive/ (incl. IT_REQUEST_*, STORAGE_AND_RAM_TESTING, BUG_HUNT, the NAMING_V2_REVIEWs).

## 4. Ask 4: what the public repo shows
- The 4 security plans are cited by web code 30 times in all (README, robots.txt, verify-human.php, setup-check.php, access_control.php,
  blast_queue.php, track_urls.php...). Moving them leaves those references pointing at nothing. Instead: write ONE short general
  `docs/` page for each (how the feature works and how to install it, with no addresses, ranges or measured limits),
  point the code at that page, and move the originals to moop-notes.
- docs/SELINUX_AND_HARDENING.md and docs/JBrowse2/technical/SECURITY.md: checked. They contain only example private ranges
  (10.0.0.0/8, 172.16.0.0/12). OK to stay public. No tracked web code contains /n/sci, SBGENOMES, smr_dev or 172.16 host addresses.

## 5. Ask 5: format version -- YES
lib/expression_functions.php ignores keys it does not know, so `"format": "expression_bundle/1"` is safe now.
Web will also read it: no key is treated as /1, and an unknown major version is logged and shown on the admin side.

## 6. Ask 2: finished plans (checked against code + git log 12-07)
Status lines that are out of date: GENE_PAGE_TRACK_IMAGE, KEGG_PATHWAY, NAMING_V2, ERROR_LOG.
- **Done:** KEGG_GENE_PAGE, KEGG_PATHWAY, SYSTEM_MONITOR, EXPRESSION_COUNT_TABLES, NAMING_V2, RETIRE_DATA, TRACKS_PROXY,
  BOT_PROTECTION (only the optional page cache left), PERMISSIONS (one known gap). MOVE_SITE_TO_OWN_ADDRESS is done once root
  installs moop-smedgd.conf and the check walk is done.
- **Decision records (keep):** MOOP_INDEXES, SITE_LAYOUT_RENAME.
- **Partly built:** SPATIAL_ATLAS (docs only), CUTTINGCLASS (core built), GENE_PAGE_TRACK_IMAGE (step 5 = compute),
  GFF_FASTA_ID_ALIGNMENT (step 4 rollout), ASSEMBLY_WITHOUT_GENE_SET, ERROR_LOG_IMPROVEMENTS, SYNTENY, EXPRESSION_ALL_SHEETS.
- **Not started:** GO_ENRICHMENT_TOOL, COMBO_TRACKS, PROTEIN_DOMAIN_VIZ, EMAIL_ALERTS, NAMING_STATEMENTS_ON_SITE, EXPRESSION_ANALYSIS.
Done plans that code cites are moved to docs/plans/, not deleted, so the code comments still point at something. The rest go to moop-notes/archive.

## 7. What web needs from compute before 0a-d / 0a-e
1. The tool repos exist, and their CI runs the Perl checks listed in §1.
2. Confirmation that no production run reads config/<tool> from srobb1/moop any more.
3. A decision on build_fts_index.sql: does the pipeline read moop's copy, or keep a checked twin?
4. Confirmation of the (2)/(3) sorting of the compute-side notes above.

## 8. CLAUDE.md -- keep in moop, move the host-specific parts out (Sofia 12-07)
**Decision:** CLAUDE.md STAYS in the moop repo (public). It is mostly code rules (bootstrap, templates, CSRF, t(), tests,
the Perl file-scope trap, SELinux/no-exec rules). Every clone and every helper session needs them, and Claude Code only
loads the file automatically from the checkout. The parts that describe THIS host move to a private
`CLAUDE_SITE.md` in moop-notes, which CLAUDE.md pulls in with one import line (`@<path to moop-notes>/CLAUDE_SITE.md`).
Before relying on the import: test what Claude Code does when the import target is missing (a machine without moop-notes).
Nothing in these parts is a secret. They are a map of this server, which a public repo does not need.

Paragraphs to move or rewrite (line numbers as of 6d75cd36):
| Lines | What | Public CLAUDE.md keeps |
|---|---|---|
| 26-37 | users.json real path + move history, web root | "users file lives outside the docroot; path = `users_file` setting; needs rw label" |
| 494-496 | site-data users.json incident (real path, mode) | the rule: credential dirs 2770, `sensitive => true` |
| 507 | root-only php-fpm log path | "the real error is in php-fpm's error log" |
| 712-722 | real users.json path; update_sites.sh + this host's site list | "update all checkouts with scripts/update_sites.sh" |
| 737, 757, 770 | /var/www/moop-site-data, /var/www/moop-cache "here" | the default rule (`<parent of root_path>/<site>-site-data`) |
| 785, 797, 571 | "lived only on this host until ..." history | the rule (anything a host needs lands in README + INSTALL + setup-check) |
| 824 | allowed outside hosts incl. tracks.stowers.org:8080 | "a new outside host goes in both CSP policies" |
| 832, 840-845 | users.json done-note; "this machine's own addresses stay on http" | "local health checks call http://127.0.0.1 -- never redirect it" |
Mentions of simrbase / cuttingclass / planosphere as EXAMPLES (175, 257, 295, 312, 533, 695) can stay. They name
sites, not server layout.

`docs/CLAUDE_HISTORY.md` (125 lines): incident stories with paths go to moop-notes. Any lesson the code still depends
on is already summarised in CLAUDE.md, or gets added there.

Do this as one more phase-2 commit, so the clean MOOPGDB/moop starts with the trimmed file. The long version stays in
srobb1/moop's history (private).

## 9. Web review of compute's plan VERSION 2 (12-07, later)
Agreed overall, including the freeze and the earlier production switch. Four points:
1. **FTS stamp: web adds it, in phase 2a, N = 1.** Every shipped organism.sqlite has `user_version` 0 today (checked:
   Entosphenus, Danio, Schmidtea), so 0 = "no stamp, older than 1". Compute copies the file after 2a. Nothing else uses
   user_version (git grep).
2. **The build-time FTS check must not point at MOOPGDB/moop yet.** MOOPGDB/moop exists only from phase 3, and in phase 4
   srobb1/moop goes PRIVATE, so a raw-GitHub fetch from srobb1 then fails and EVERY build stops. Make the URL a setting
   (FTS_SQL_URL in repos/settings/moop-pipeline/). Use srobb1/moop raw until phase 4, then switch it in the same step as the
   sites. Add it to the phase 4 checklist.
3. **Old CLAUDE.md text survives in the new public history.** filter-repo by path cannot drop a file that is still in HEAD, so
   the host-specific paragraphs remain in older versions of CLAUDE.md and docs/CLAUDE_HISTORY.md. Either accept that (they
   were public already), or run `filter-repo --replace-text` on the few strings (paths, host names). That rewrites only old
   versions, so HEAD's tree and the tree-hash proof are unchanged. Sofia to choose; web suggests accepting it.
4. **Where moop-notes lives on the web server: OUTSIDE the document root** (e.g. /var/www/moop-notes), never under
   /var/www/html, because nginx serves that tree and moop-notes is private. CLAUDE.md's import line points there.
