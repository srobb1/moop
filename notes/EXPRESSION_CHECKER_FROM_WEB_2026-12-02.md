# Expression bundle checker — hand-off from web to compute (2026-12-02)

**For:** the compute-box agent. **Decided by Sofia (2026-12-02):** the checker runs on the
**compute box, before shipping**, so compute writes it and owns it, in the pipeline tree
(e.g. `config/build_and_load_db/scripts/check_expression_bundle.pl`). Web writes nothing there.

## 1. `check_expression.php` does not exist

It was planned (`notes/EXPRESSION_COUNT_TABLES_PLAN.md` step 2, `notes/EXPRESSION_BUNDLE_SPEC.md`
§"What the web server does") and never built. **`copy2moop_v2.sh:324` already tells people to run
`php scripts/check_expression.php <organism>`**, which fails with "file not found". Please point that
line at the new checker (or drop it) when the checker lands.

## 2. Where the real rules are

The spec (`notes/EXPRESSION_BUNDLE_SPEC.md`) says what a **correct** bundle looks like. What the
**site actually does** with a bundle is decided by code, and that is what the checker must agree
with. All in `lib/expression_functions.php` (line numbers as of commit 2026-12-02):

| What | Function | Line |
|---|---|---|
| Which experiments are read, in what order; experiment-level skips | `moop_expression_bundle_experiments()` | 622 |
| How a gene's row is found and its values parsed (gene page, API, tool) | `moop_expression_bundle_values()` | 688 |
| `samples.tsv` rules | `moop_expression_read_samples()` | 270 |
| Full-matrix parser (stricter; used by tests and imports, not by the pages) | `moop_expression_read_matrix()` | 57 |
| `unit` rule | `moop_expression_unit()` | 32 |
| Overrides (web-side file; compute cannot see it — skip) | `moop_expression_override_problems()` | 592 |
| Gene page caller (exact gene id) | `tools/parent.php` | 557 |
| Who may see an experiment | `moop_access_level_to_setting()` in `lib/access_rules.php` | 187 |

An existing web-side importer, `scripts/expression_import_htseq.php`, builds `counts.tsv` + `qc.tsv`
from a directory of htseq files; it shows the intended output format.

## 3. The rules, as the code enforces them

Two kinds of failure, and the second is the dangerous one:

- **Experiment hidden** — the site logs "expression: skipping …" and the experiment disappears from
  every page.
- **Silent** — no error anywhere; a gene just shows no expression, or the wrong people can see it.

### ERROR — the experiment is hidden on every page

1. `experiment.json` missing, not valid JSON, or not an object.
2. `label` missing or blank.
3. `tpm.tsv` missing/unreadable, or its header has no sample columns.
4. `samples.tsv` missing. (The spec allows no samples.tsv; the bundle reader does not.)
5. `samples.tsv` header lacks `sample_id` or `group` (matched case-insensitively).
6. A `samples.tsv` row names a sample that is not a `tpm.tsv` header column, or names one twice.
7. A `tpm.tsv` header column is not listed in `samples.tsv`.

### ERROR — silent, or hides the experiment only on the pages of some genes

The page reads `tpm.tsv` line by line and parses ONLY the requested gene's row, so a bad row breaks
just that gene's page and nothing reports it. **The checker must parse every row.**

8. **IDs must be the gene set's exact GENE uniquenames** (the root feature, `feature_type` `gene`,
   e.g. `NV2g010624000.1`, `gene-SMED30030028`). The page looks up the exact string — no version
   stripping, no transcript-to-gene mapping (that exists only in `moop_expression_match_ids()`, used
   by imports). **Any id not in the gene set = no data on that gene's page.** Report the count and
   examples.
9. The **header must be the first line** and must start with an id cell (`gene_id`). The page takes
   line 1 as the header and drops its first cell: R's `write.table()` header (one cell short) loses
   the first sample, and a `#` comment line above the header becomes the header — both then fail
   rule 6/7 and hide the experiment. (`read_matrix` tolerates both; the page does not.)
10. No quoting. The page does not strip quotes from ids or values; `"NV2g…"` never matches.
11. A value cell must be empty, exactly `NA`, or a non-negative number (`1.2`, `3`, `1.34756e+06`).
    `NaN`, `na`, `Inf`, negatives or text break that gene's page. (`read_matrix` accepts `NaN`; the
    page does not — follow the page.)
12. Every row has the header's number of cells (a short row breaks that gene's page).
13. An id appears once (the page takes the first and silently ignores later ones).
14. `tpm.tsv` uncompressed (the page opens it as plain text; only `read_matrix` reads `.gz`).
15. `detect_threshold`, if present, must be a number (a string is silently read as 0 → everything
    "detected"). Absent/null = 1.

### WARNING — works, but someone should look

16. **`access_level` missing or not one of `PUBLIC` `COLLABORATOR` `IP_IN_RANGE` `ADMIN`** → the
    experiment is **admins-only** unless an admin sets it on the site (`metadata/access_rules.json`,
    which compute cannot see). Say so plainly; it is a valid choice for unpublished data.
17. Gene-set coverage: fewer than 50% of the gene set's genes have a row. (Live bundles: Nvec 100%,
    Davies 98%.) Genes without a row show "no data" — fine for a few, a red flag for many.
18. `group` empty on a row → the sample's own name is shown as its group.
19. `unit` not matching `^[A-Za-z][A-Za-z0-9 ./-]{0,11}$` → shown as `TPM`.
20. Rows not byte-sorted. **The pages do not need the order** (they scan), so this is not an error;
    the spec asks for it for stable diffs and a possible future tabix index.
21. `counts.tsv` absent. Required by the spec, read by no page. Davies 2017 is the legitimate
    exception: GEO deposited RPKM only, no counts (said in its `summary`).
22. When `unit` is `TPM`: a sample column whose sum is not ~1,000,000 (±0.1%), or — if `counts.tsv`
    is present — TPM recomputed from counts and exon-union lengths differing by more than 0.1%.
    Skip for other units (Davies is RPKM; its column sums run 340,000–6,000,000, correctly).
23. `qc.tsv` present: a sample whose `assigned_to_genes` share is far below the others (the
    2026-10-09 wrong-strand case: 3–7% vs ~40%).

Single-cell bundles (`assay: scrna`) add the rules in `notes/EXPRESSION_SINGLE_CELL_SPEC.md`.

## 4. Baseline — the live bundles pass

Checked on the web server 2026-12-02: all four live bundles (NV2: Dunn, Lotan, Technau; Smed
smed_20140614: Davies 2017) have header `gene_id`, byte-sorted ids, every id a gene of the gene set,
no bad values, `access_level` PUBLIC. NV2 column sums are exactly 1,000,000. Run the new checker on
copies of these first: it should report no errors (Davies: warning 21 only).

## 5. Suggestions

- Exit non-zero on any ERROR so `copy2moop_v2.sh` can refuse to ship; print warnings but exit 0.
- Check against the compute copy of the gene set's GFF / `organism.sqlite` gene uniquenames — the
  same ids the site loads.
- **Keeping the two sides in step:** the rules above live in PHP on the web side; a Perl checker
  restates them. If web changes one of these functions, it must write a new `*_FROM_WEB_*` note.
  If that proves fragile, web can add example bundles (one good, one per break, each with its
  expected verdict) under `tests/fixtures/expression_bundles/` for both sides to test against —
  ask Sofia.
- Spec contradiction to settle in the spec when you next edit it: §`experiment.json` still calls
  `access_level` "required", while §Overrides says access is set in `access_rules.json` since
  2026-11-13. What the code does: rule 16.
