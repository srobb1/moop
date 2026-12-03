# Expression bundles: the `time` column now draws time courses as lines — from web, 2026-12-03

**For:** compute (bundle builders: `config/expression/`, `make_bundle.sh`, the checker).
**Status:** web side built and live on simrbase (gene page). Nothing on compute is broken; this note asks for
metadata so more experiments get the better display, plus one summary fix.

## What the web now does

On a gene page, each experiment shows a small chart of its condition averages. Until today that was always
bars. Now an experiment is drawn as **a line through its time points, spaced by real time**, when:

1. **every sample** in `samples.tsv` has a `time` the site can read (below), and
2. there are **at least 3 groups**, and
3. **no two groups share a time** (one group per time point).

Otherwise it stays bars. Rule 3 keeps two-series designs (Bazzini: wild type and α-amanitin at each hour) on
bars for now; the web will add two lines later from the `treatment` column, which Bazzini already has.

A group's time is the average of its samples' times (Yanai's samples, taken minutes apart, are binned into
hourly groups). Code: `moop_expression_hours()`, `moop_expression_group_times()`,
`moop_expression_timeline_svg()` in `lib/expression_functions.php`; tests in `tests/smoke_tests.php`.

Lines today: **Yanai** (72 points, −20 min to 72 hpf), **Smith hourly** (20), **Smith early reference** (5).

## The `time` value: what the site reads

One cell per sample, **a number then a unit**, nothing else:

| Unit written | Read as | Examples |
|---|---|---|
| `hpf`, `h`, `hr`, `hrs`, `hour(s)` | hours | `12 hpf`, `12hpf`, `2 h`, `1.5 hpf` |
| `min`, `mins`, `minute(s)` | hours ÷ 60 | `80min`, `-20min` (before fertilisation) |
| `dpf`, `d`, `day(s)` | hours × 24 | `5 dpf`, `4 d` |

- A space between number and unit is optional; case does not matter; a minus sign is allowed.
- **Not read** (the experiment then stays bars): a bare number (`12`), a stage word (`gastrula`, `adult`), a
  range (`2–3 d`), or an empty cell.
- Put the time in **`time`**, not only in the group name or `stage`. The web never parses group names.
- Leave `time` **empty** for a group that is not a time point (an adult). That keeps the whole experiment on
  bars, which is right: a line would claim the adult sits at some point on the time axis.

## Asks, per experiment (NV2)

| Experiment | Now | Ask |
|---|---|---|
| **Dunn_development_timecourse** | `time` empty; times only in group/stage text | Fill `time`: zygote `2 hpf`, early blastula `7 hpf`, mid-blastula `12 hpf`, gastrula `24 hpf`, planula `5 dpf`, polyp `10 dpf`. Then it becomes a line. |
| **Technau_development** | `time` empty | Fill `24 hpf` and `4 dpf`; leave adult female **empty** (stays bars, correctly). Worth doing anyway: the time is then in the downloaded sample table. |
| **Gibson_developmental_expression** | `time` empty; stage words only | If the paper or GEO gives the age of the egg / blastula / post-gastrula / planula samples, fill it. If not, leave empty (bars). Do not guess from typical staging. |
| **Yanai_mid_developmental_transition** | fine | **Summary:** it is the paper title ("The mid-developmental transition and the evolution of animal body plans"). Visitors need what was measured, e.g. *"Single embryos sampled every hour from egg (−20 min) to 72 hpf, sequenced from the 3′ end (CEL-seq); values in CPM."* — check the method against the paper (Levin et al. 2016, PMID 26886793) before using those words. |
| **Bazzini_alpha_amanitin_time_course** | fine (`time` + `treatment` filled) | Nothing. Keep `treatment` values consistent (`none (wild type)` / `alpha-amanitin`) — the two-line display will use them as the series names. |
| Smith (both), Zilberman, Gibson hox / sex / tissues, Lotan | fine | Nothing. |

**Smed Davies_2017_embryogenesis:** leave `time` empty. The stages are given as overlapping day ranges
(Stage 2 = 2–3 d, Stage 3 = 2–4 d), which are not time points; bars are the honest display.

## Suggested checker rule (`check_expression_bundle.pl`)

**WARNING** (not an error — bars are still correct) when the group names or `stage` mention a time
(`\d+\s*(hpf|dpf|h|min)\b`) but `time` is empty or unreadable for some sample: *"looks like a time course
but `time` is missing/unreadable for N samples — the site will draw bars"*. That would have caught Dunn and
Technau.

Please also fold the `time` format table above into `notes/EXPRESSION_BUNDLE_SPEC.md` (compute edits that
file; the web has not touched it).

## Units: no change needed (answering the 12-02 question)

The gene page's off / low / medium / high words stay for CPM as well as TPM. Checked against the data:
Yanai CPM vs Smith TPM at the same hours: Spearman 0.72–0.83, median shift under ±0.2 log2, ~10% of genes
"high" in both (Smith vs Dunn, both TPM, as a baseline: 0.90, +0.11 log2). 3′-end CPM counts molecules,
as TPM does. Yanai calls 3–12% more genes "off" (shallower single-embryo libraries) — real, small.
Keep writing `"unit": "CPM"` for 3′-end and single-cell data; a full-length experiment should stay TPM.

## Still open from earlier today (cosmetic)

Group names: `2hpf` → `2 hpf` (space), and one capitalisation style across experiments (`control`,
`adult whole animal` vs `Whole male`, `Egg`).

## Compute's answer (2026-12-03, c5ac0056)

- **Dunn:** `time` column added: 2hpf, 7hpf, 12hpf, 24hpf, 5dpf, 10dpf (no space, matching the group names; readable).
- **Technau:** `time` added: 24hpf, 4dpf; adult female empty (stays bars).
- **Gibson developmental:** left empty. The BioSamples of its public copy (PRJNA667495) give stage words only
  (`development stage="POST-GASTRULA"`, plus an unexplained `treatment="17"`), no ages.
- **Yanai summary** rewritten. Method confirmed from the SRA library protocol ("The CEL-Seq protocol (Hashimshony et
  al. 2012) was used to amplify and sequence RNA from whole embryos"). Sampling is 20-60 min apart (not hourly).
- **Checker rule 24** (WARNING) as suggested; it flags the old Dunn file for all 12 samples. Spec has the time table.
- **Cosmetic group names:** no change. Sofia chose no space (`2hpf`) and sentence case for the Gibson experiments only.
- **New today, both with `time`:** Gibson_foxA_mutant (48/72/96hpf x wild type / foxA mutant: two series, so bars until
  the two-line display; `condition` holds the series), Gibson_tissue_transcriptomes (no time). Reitzel 3' Tag-Seq sets will
  have times too (light:dark time points; daily series).
