# Crosswalk files that describe themselves -- web proposal for compute (2026-12-08)

Sofia agreed (2026-12-08): the per-organism crosswalk entries should leave `config/site_config.php`.
This note proposes where they go and asks compute for one builder change. Nothing changes until compute
answers; today's files keep working throughout.

## The problem
- `config/site_config.php` is the app's shipped defaults, the same file on every MOOP site. Its
  `'crosswalk'` block is 178 of its 877 lines and describes 10 simrbase organisms. Planosphere and
  Cutting Class have no crosswalk files but get the whole block on every update.
- Adding a crosswalk therefore means editing web code, which is how compute ended up editing a web
  file in a8840998. That was not compute's mistake so much as a sign the information is in the wrong place.
- Most of an entry is facts about the file that compute already knows when it builds it: which
  sources are hubs, each source's MOOP assembly and gene set, and which source holds a hub's transcripts.

## The proposal
Split each entry by who knows it:

| Part | Examples | Owner | New home |
|---|---|---|---|
| Structure | hubs; each source's `assembly`, `gene_set`; a hub's `transcripts` source; genes vs transcripts | compute | `crosswalk.sqlite`, new `meta` key `sources` |
| Display | title, labels, source groups, outside links (`url`, `about`), `always_show` | Sofia (Admin -> Rosetta Stone) | site data (`crosswalk_display` in `config_editable.json`), as Nematostella already does |

A crosswalk then needs no web change to appear: compute ships the file, the page lists it (still
hidden from the public until the organism has a group, as today), and an admin adjusts the labels.

## One conf file per crosswalk -- the one that already exists
Every crosswalk.sqlite is built from one per-organism `rosettastone.conf` (Smed's:
`config/rosettastone/examples/schmidtea_mediterranea/`). It already names the hubs (`REFERENCE_GENESETS`,
`TRANSFER_HUBS`) and the gene-set folder (`SPECIES_DIR`, from which each set's assembly follows). So that
conf is the one place this information should be written; what it lacks is each source's `ids` type and
label. The builder then copies it into the sqlite, so the file on the web server is self-contained.

Why copy it INTO the sqlite rather than ship the conf (or a `crosswalk.json`) next to it: one file can
never be half-copied or out of step with its own description. And labels an admin changes on the site
live in site data, so a re-shipped file never overwrites them.

## What we ask compute to write
One new `meta` row, `sources`, a JSON object with one entry per source in `map` (and per alias-only source):

```json
{
  "schMedS3h1_WBPS19":             {"hub": true, "ids": "genes", "assembly": "schMedS3h1", "gene_set": "schMedS3h1_WBPS19",
                                    "transcripts": "schMedS3h1_WBPS19_transcripts",
                                    "label": "Rink lab, H1 gene models (schMedS3 h1, WormBase ParaSite)"},
  "schMedS3h1_WBPS19_transcripts": {"ids": "transcripts", "assembly": "schMedS3h1", "gene_set": "schMedS3h1_WBPS19",
                                    "label": "Rink lab, H1 transcript models (schMedS3 h1, WormBase ParaSite)"},
  "dd_Smed_v4":                    {"ids": "transcripts", "label": "Rink lab, Dresden v4 (PlanMine)"}
}
```

| Field | Required | Meaning |
|---|---|---|
| `hub` | hubs only | `true` for a hub (today's `meta.hubs` keys; keep `meta.hubs` as it is) |
| `ids` | yes | `genes`, `transcripts`, `proteins`, `probes` or `other`: what the ids in this source ARE. This is what the labels got wrong today (13 transcript-only sources said "gene models", fixed in 08f0e6df). |
| `assembly`, `gene_set` | when the set is on MOOP | MOOP names (the folder names), so ids link to MOOP gene pages. Omit for outside sets. |
| `transcripts` | hubs only, when they have one | the source holding that hub's transcript ids |
| `label` | recommended | a default name for people. Admin can override it; without either, web shows the source name. |

The key is optional in `crosswalk/2`: a file without it works as today (web falls back to the
site_config entry). No change to `map`, `alias` or `unlinked`.

## What web will do
1. Read `meta.sources` when present. Order: admin override (site data) > `meta.sources` > the
   site_config entry (legacy, only until every file has the key).
2. Warn on Admin -> Rosetta Stone if a `gene_set`/`assembly` named in the file is not on the site
   (today a typo there fails silently as an id with no link).
3. Once every shipped file carries `meta.sources`: move simrbase's display settings (group names, the
   `url`/`about` links, Smed's `always_show`) into simrbase's site data, then delete the
   `'crosswalk'` block from `site_config.php`, leaving only a commented example.

## Questions for compute
1. Can the builder write `meta.sources` from each organism's `rosettastone.conf` (plus a label and `ids`
   type per source, new there; a small `sources.tsv` beside the conf is fine if that is easier)? Web can
   send the current labels for all 10 organisms as a starting file.
2. Smed's `ambiguous_ids` (Contig numbers that mean different sequences in the Newmark ESTs vs the SE3
   array, and which papers used which) came from your analysis
   (`notes/archive/ANATOMY_IDS_FROM_COMPUTE_2026-11-19.md` section 5). Should that go in the file too
   (a `meta` row `ambiguous_ids`), or stay web-side as site data? Web leans to the file: it is a fact
   about the ids, not a display choice.
3. For the 10 files already shipped, can you add the `meta` row without a rebuild (one `INSERT` into
   `meta`, then the usual copy)? Otherwise it can wait for each organism's next routine rebuild, since
   the fallback keeps them working.

Until this lands: send new crosswalk entries to web as a ready-to-paste note (agreed today).
