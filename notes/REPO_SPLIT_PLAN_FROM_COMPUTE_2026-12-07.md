# Repo split plan -- from compute, for web review (2026-12-07)

**Status:** plan agreed with Sofia on the compute side 2026-12-07; nothing split, created or pushed yet.
Please review and answer in a note back (REPO_SPLIT_PLAN_FROM_WEB_<date>.md).

## Asks for the web side
1. Review the whole plan, especially anything the web code needs that would leave the repo.
2. **Completed plans:** check which notes/*_PLAN.md are done and can be removed (Sofia's request).
3. **Sort notes/ (124 files) into three groups** (section "Notes and web code for compute"):
   (1) web design plans still cited by web code -> stay with moop (e.g. docs/plans/);
   (2) format specs -> moop docs/; methods -> the tool repo that produces the data;
   (3) hand-offs / working lists -> moop-notes (private). Compute will sort the compute-side notes.
4. **Public repo check:** srobb1/moop is public. Which plans/docs describe this site's own protection setup and should go
   to the private moop-notes (candidates: BOT_PROTECTION_PLAN, PERMISSIONS_PLAN, CAPACITY_TEST, TRACKS_PROXY_PLAN;
   docs/SELINUX_AND_HARDENING.md, docs/JBrowse2/technical/SECURITY.md)?
5. **Expression bundle format version:** OK to add `"format": "expression_bundle/1"` to experiment.json, spec kept in moop docs/,
   checker in moop-expression states the version it checks?
6. Anything in lib/, tools/pages or tests/ that reads config/build_and_load_db, config/expression, config/oma,
   config/orthofinder or config/rosettastone at run time? (Compute found comment references only.)

---

# Repo split map (2026-12-07)

Source: srobb1/moop (one repo: website + compute pipeline + tools). Target: 8 repos in MOOPGDB
(7 code repos, public by default; moop-notes PRIVATE).
Production checkouts go to /n/sci/SCI-004223-SBGENOMES/repos/<repo>/<version>/ with a `current` symlink
(all except moop-web). Edits happen in dev clones, then tag -> release into repos/.

## Naming + home (Sofia 12-07)
- The web repo KEEPS the name **moop** (not moop-web); everything goes into the **MOOPGDB** org:
  MOOPGDB/moop, moop-pipeline, moop-expression, moop-oma, moop-orthofinder, moop-rosettastone, moop-orgdb, moop-notes (private).
- **DECIDED (Sofia 12-07): option B.** Create MOOPGDB/moop NEW from a filter-repo copy of srobb1/moop (code history kept;
  notes/, the tool/pipeline dirs and the private plans dropped), then make srobb1/moop private (or private + archived).
  Commit IDs change, so the web server's clone and compute's clone are re-cloned from MOOPGDB/moop.
  Issues/PRs stay on srobb1/moop (not moved). First check that the name MOOPGDB/moop is free.
  (Not chosen: option A = transfer srobb1/moop + force-push rewritten history; old commits would survive in forks/caches.)
(Below, "moop-web" = MOOPGDB/moop.)

## What goes where

| New repo | From srobb1/moop | Files | Also bring in (NOT in git today) |
|---|---|---|---|
| **moop-web** | everything else: admin api css data docs images includes jbrowse2 js lib metadata organisms scripts tests tools, .github (CI is PHP/JS only) | ~2,850 | - |
| **moop-pipeline** | config/build_and_load_db (109), config/chromatin (3), config/track_sheets (4), config/synteny (8) | ~125 | - |
| **moop-expression** (added 12-07) | config/expression (28: make_bundle.sh, count/draft/check scripts, tests/, realign/ per-study scripts) | 28 | - |
| **moop-oma** | config/oma (11) | 11 | from OMA_TEMPLATE_RUNS/<template>/OMA.2.7.0: oma-part1.sh, oma-part2.n68.sh, oma-part3.sh, mapGO/get_OMA_GO_terms.sh, parameters.drw (our edits; the rest of OMA.2.7.0 is the OMA download, not ours) |
| **moop-orthofinder** | config/orthofinder (7) + config/build_and_load_db/scripts/build_clade_homologs.py | 8 | - |
| **moop-rosettastone** | config/rosettastone (21) | 21 | moop/rosettastone/chameleon_aliases/make_old_id_aliases.py (new 12-07) |
| **moop-orgdb** | - (config/orgdb was never committed) | 5 | config/orgdb/* (untracked, start the repo from these) |
| **moop-notes** (PRIVATE) | notes/ (124 files, with history) | 124 | - |

chromatin / track_sheets / synteny stay in moop-pipeline for now (split later if wanted).
FastOMA code is gone from the repo (removed 11-12); fastoma_v2/ in dev still has the software + runs.

## Who uses whom (the cross-links to cut)

Tools -> pipeline:
1. **moop-oma -> moop-pipeline**: make_oma_db_files.pl calls `$RealBin/../build_and_load_db/analysis_parsers/find_reference_genome.pl`
   (and its header names clean_protein_fasta.pl). Both are also used by process_one_geneset.sh.
   Fix: oma.conf gets `MOOP_PIPELINE=` (-> repos/moop-pipeline/current/config/build_and_load_db); the script uses that.
2. **moop-orthofinder -> moop-pipeline**: run_orthofinder.sh calls `$HERE/../build_and_load_db/scripts/build_clade_homologs.py`.
   Fix: move build_clade_homologs.py into moop-orthofinder (it is used only there; the format spec is the web's
   docs/CLADE_HOMOLOGS_FORMAT.md). Then no link left.
3. **moop-rosettastone**: self-contained (scripts/lib.sh shared inside it). Reads MOOP build folders as data; writes
   crosswalk.sqlite into them. Only a hard path in examples/schmidtea_mediterranea/rosettastone.conf (example; fine).
4. **moop-orgdb**: self-contained. Reads MOOP build output as data. Hard paths in run_all_orgdb.sbatch
   (HERE=, DATA_ROOT=) -> use the script's own dir + a settings file.

Pipeline -> tools:
5. **moop-pipeline -> OMA runs (data, not code)**: paths.sh OMA_BASE + OMA_REFERENCE_RUN; process_one_geneset.sh,
   copy2moop_v2.sh, ready_to_build.sh, remake_readable_gene_names.sh read run folders (Output/, mapGO/go.tsv, DB/).
   The OMA parsers (analysis_parsers/parse_OMA_*.pl, OmaHogOrthologs.pm, parse_OMA2GO) stay in the pipeline:
   they write MOOP's own files. No code link to moop-oma.
6. **moop-pipeline -> crosswalk / clades (data)**: copy2moop ships data/<Org>/crosswalk.sqlite and data/.clades/.
   No code link.

Pipeline -> expression:
6b. **moop-pipeline -> moop-expression**: copy2moop_v2.sh runs `$SCRIPT_DIR/../../expression/check_expression_bundle.pl` before
   shipping a bundle. Fix: setting EXPRESSION_CHECKER (-> repos/moop-expression/current/check_expression_bundle.pl).
   Hard paths: realign/reitzel_count.sbatch, count_gibson_named_folders.sbatch, draft_gibson_named_folders.py, reitzel_draft_bundles.py.

**Expression bundle spec (decided 12-07): ONE copy, with the reader.** EXPRESSION_BUNDLE_SPEC.md + EXPRESSION_SINGLE_CELL_SPEC.md
-> moop-web docs/ (same rule as crosswalk/clade formats). Add a format version: experiment.json gets
`"format": "expression_bundle/1"` (none today). The checker in moop-expression = the executable spec: it states the format
version it checks and links to the spec at that version; a format change on the web bumps the version, then the checker follows.
moop-expression carries code only + that pointer. EXPRESSION_METHODS.md -> moop-expression docs/.

Web <-> pipeline:
7. No code link. The pipeline only names web files in comments (lib/expression_functions.php rules in
   check_expression_bundle.pl; lib/functions_json.php mentions config/oma/OMA_SET_AND_NAMING.md).
   Formats the web defines and the tools write: docs/CROSSWALK_FORMAT.md, docs/CLADE_HOMOLOGS_FORMAT.md
   (stay in moop-web; tools link to them).
8. **notes/** -> its own PRIVATE repo moop-notes (decided 12-07, see "Notes and web code for compute" below).

## Notes and web code for compute (decided 12-07)

**moop-notes (private repo)** holds the hand-offs between web Claude and compute Claude:
```
moop-notes/
  to_web/        compute -> web hand-offs   (e.g. CROSSWALK_UNLINKED_FROM_COMPUTE_2026-11-19.md)
  to_compute/    web -> compute hand-offs
  archive/       closed items, moved here when done
  README.md      naming rule + how to hand off
```
- Why not in the code repo: on main the notes mix into code history and get deployed with the site; an orphan
  `notes` branch needs a second worktree and is easy to commit to by mistake. Why private: notes hold cluster
  paths, server layout, job details and unreleased data plans; MOOPGDB repos are public by default.
- Both sides clone it fully, `git pull` at the start of a session, commit their notes (history = who answered what, when).
- The 124 existing notes move with history (`git filter-repo --path notes/`), then sort into to_web/to_compute/archive.
- **Format specs stay in moop-web docs/** (CROSSWALK_FORMAT.md, CLADE_HOMOLOGS_FORMAT.md, ...): they describe what the
  web code reads, so they change in the same commit as that code. Notes link to them.

**Correction (12-07, after checking): notes/ is three kinds of file, not only hand-offs** (124 files; 42 are cited in web code comments):
1. Web design plans, cited by web code (PERMISSIONS_PLAN, CUTTINGCLASS_PLAN, TRACKS_PROXY_PLAN, RETIRE_DATA_PLAN,
   SYSTEM_MONITOR_PLAN, BOT_PROTECTION_PLAN, ...) -> STAY with moop-web (e.g. moop-web docs/plans/), so the code comments still resolve.
2. Shared format specs + methods (EXPRESSION_BUNDLE_SPEC, ASSEMBLY_STATS_SPEC, BUSCO_GENE_SET_SPEC, EXPRESSION_SINGLE_CELL_SPEC
   -> moop-web docs/ with the other format specs; EXPRESSION_METHODS -> moop-expression docs/; GENE_NAMING_METHODS, NAMING_* -> moop-pipeline docs/).
3. Hand-offs and working lists (*_FROM_WEB_*, *_FROM_COMPUTE_*, requests/replies, SITE_WORK_LIST, reviews, data TSVs) -> moop-notes.
   Sort file by file before the split (list to review with Sofia).
Completed plans: the web side checks which plans are done and removes them (Sofia 12-07).

**srobb1/moop IS PUBLIC (Sofia 12-07)** -> notes/ (paths, hostnames, job ids, data plans, protection setup) is public now, history included.
Scan 12-07 of the current tree: NO real secrets (only placeholders: YOUR_TOKEN, example password in an archived diagram,
truncated sample JWT header, secrets.php.example). History not scanned yet.
Consequences:
- moop-web = a NEW repo made with git filter-repo WITHOUT notes/ (and without whatever goes private) -> clean history.
  Do NOT just rename srobb1/moop to moop-web (its history keeps every note).
- After the split: make srobb1/moop private or archive it.
- Site-specific security plans go to moop-notes (private): BOT_PROTECTION_PLAN, PERMISSIONS_PLAN, CAPACITY_TEST, TRACKS_PROXY_PLAN.
  Generic docs (docs/SELINUX_AND_HARDENING.md, docs/JBrowse2/technical/SECURITY.md) can stay public after a web-side check for site details.
- Before pushing any new public repo: secrets scan over the FULL history of the fresh clone.
Privacy check before moop-web goes public: some plans describe security (BOT_PROTECTION_PLAN, PERMISSIONS_PLAN, CAPACITY_TEST,
docs/SELINUX_AND_HARDENING.md, docs/JBrowse2/technical/SECURITY.md). If moop-web is public, those move to moop-notes (private) instead.

**Full read-only clone of moop-web for compute**: /n/sci/SCI-004223-SBGENOMES/dev/smr_dev/repos/moop-web (full checkout,
not sparse: ~3k files; lets compute grep the PHP to check that both sides agree, e.g. lib/crosswalk.php, lib/expression_functions.php).
Rule: `git pull` before reading; never edit or commit there.

## Settings files (git-ignored, site-specific)
oma.conf, orthofinder.conf, the *_moop.conf RosettaStone configs (now in moop/rosettastone/), OrgDb paths.
They must live OUTSIDE the versioned checkouts: proposed /n/sci/SCI-004223-SBGENOMES/repos/settings/<repo>/.

## Hard-coded /dev/smr_dev paths to fix in the new repos
moop-pipeline: paths.sh defaults (REFERENCE_DATA, OMA_BASE) + 8 files in config/build_and_load_db/scripts,
9 in config/expression/realign, 1 track_sheets, 1 chromatin. moop-oma: 2. moop-rosettastone: 1 (example).
moop-orgdb: run_all_orgdb.sbatch. Plus untracked: ~144 configs/sbatch files outside the repo (fix during the move).

## How to split (git)
- The local clone is a partial clone (blob:none) with a missing commit (c961ed68); history tools fail on it.
  Do the split from a FRESH FULL clone in dev (git clone --no-local / plain clone), not from this one.
- One `git filter-repo --path config/<tool>/ --path-rename config/<tool>/:` per tool keeps each tool's history.
  build_clade_homologs.py: add `--path config/build_and_load_db/scripts/build_clade_homologs.py` to the OrthoFinder split.
- moop-pipeline: filter-repo with the 5 config dirs. moop-web: the original repo minus those paths (or keep
  srobb1/moop as moop-web and just delete the moved dirs in one commit).
- First commit the open work: make_clade_set.py (assembly/gene_set choice, 12-07); config/orgdb goes straight
  into moop-orgdb.
- Sofia creates the empty MOOPGDB repos (public by default); nothing is pushed without her OK.
- Each new repo: README, LICENSE, a small CI (bash -n, python -m py_compile, perl -c), first tag v1.0.0.

## Order
1. Commit open work in srobb1/moop; fresh full clone in dev.
2. Split locally (filter-repo, history kept): moop-pipeline, moop-expression, moop-oma, moop-orthofinder, moop-rosettastone,
   moop-orgdb, moop-notes, and the filtered moop (web). Fix the cross-links (items 1, 2, 4, 6b) and hard paths; test each from dev.
3. Secrets scan over the full history of the fresh clone. Sofia creates the empty MOOPGDB repos (moop, moop-pipeline,
   moop-expression, moop-oma, moop-orthofinder, moop-rosettastone, moop-orgdb; moop-notes PRIVATE); push; tag v1.0.0.
4. Release v1.0.0 of each into repos/<repo>/v1.0.0 + current; settings into repos/settings/.
5. MOOPGDB/moop (filtered: no tool/pipeline dirs, no notes/) is the web repo from now on; srobb1/moop -> private (archive);
   web server re-clones from MOOPGDB/moop; web side clones moop-notes; compute makes the full
   read-only moop-web clone in dev/smr_dev/repos/moop-web and drops the old sparse clone after the move.
5b. Sofia makes a production release of moop-web (first release without the tools / notes).
6. Data move (moop -> SBGENOMES/moop, comparative_annotations/, orgdb/), point everything at repos/*/current.
