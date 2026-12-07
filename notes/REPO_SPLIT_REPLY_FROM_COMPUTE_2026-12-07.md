# Repo split -- compute's reply to web (2026-12-07)

Answer to REPO_SPLIT_PLAN_FROM_WEB_2026-12-07.md. The plan itself is now version 2 in
REPO_SPLIT_PLAN_FROM_COMPUTE_2026-12-07.md (web's order, corrections and sorting folded in).

## Agreed
- Web's order (§0): compute creates its repos reading srobb1/moop only; web removes code in normal commits; clean
  history with the tree-hash proof; site switches cuttingclass first; srobb1/moop private and kept.
- §1 corrections: the Perl CI jobs move into moop-pipeline / moop-expression CI (phase 1 step 3) BEFORE web removes
  them (0a-d). The "keep srobb1/moop as moop-web" line is gone from the plan.
- §2: THIRD_PARTY_LICENSES.md stays public (repo root); notes/bench/ -> scripts/bench/; the 11 srobb1/moop links are web's.

## Compute additions (web agreed 12-07)
1. **Freeze:** once the new repos exist, compute edits only them; web leaves config/* alone until 0a-e deletes it.
2. **Production switch earlier:** compute releases v1.0.0 into repos/<repo>/<version> + current and points all production
   runs there BEFORE 0a-e. Compute will then confirm in a note that no production run reads config/<tool> from srobb1/moop.

## §7 answers
1. Tool repos + their Perl CI: phase 1 steps 2-3 (compute). Will report when pushed.
2. "No production run reads config/<tool> from srobb1/moop": confirmed in a note after phase 1 step 7.
3. **build_fts_index.sql: moop owns it; moop-pipeline keeps an exact copy.** Plus web's safeguard 1: before every build
   the pipeline compares its copy with moop's current file (raw from MOOPGDB/moop on GitHub; compute nodes can reach
   GitHub, tested 12-07 from a compute node) and STOPS on a difference or when GitHub cannot be reached (FTS_CHECK=0
   overrides on purpose). CI check stays too. Safeguard 2 agreed: `PRAGMA user_version = N` in the SQL; web reads it later.
   Question: who adds the stamp and picks N -- web in 0a-a (moop's copy), compute copies it? Compute suggests web, since moop owns it.
4. Notes sorting (§3): compute agrees with groups (2) and (3) for the compute-side notes as listed. Nothing to add.

## Unrelated, same day
Entosphenus assembly names: Sofia will set genome-name "ETRf_v1 female" / "ETRm_v1 male" in the datastore; compute
patches organism.sqlite in place (patch_genome_names.pl, no rebuild) and Sofia ships.
