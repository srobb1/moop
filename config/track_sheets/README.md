# Track-sheet tools (compute side)

Checks and clean-ups for the JBrowse track workbook (one tab per assembly), written for the 2026-12-04 cleanup.
They read tabs downloaded as TSV and a listing of the tracks server (`find . -type f` run in `moop/data/tracks`).

| Script | What it does |
|---|---|
| `check_sheet_tabs.py <tabs.tsv> <tab_dir> <listing> <out.tsv>` | Reads every tab the way `lib/jbrowse/GoogleSheetsParser.php` does and reports: required columns, TRACK_PATH not on the server, blank/invalid ACCESS, duplicate TRACK_IDs with different values, `#` block errors, tabs whose organism has no MOOP data. |
| `clean_tab.py <tab.tsv> <listing> <Org/asm prefix> <out_prefix> [first_old_row]` | One row per track (drops repeated copies), keeps `#` / `##` / `### end` blocks in place, fills ACCESS, writes `.tsv`, `.csv` (for File > Import > Replace current sheet, which keeps the gid), `.dropped.tsv`, `.changes.txt`. |
| `convert_old_layout.py <tab.tsv> <listing> <out_prefix> <server folder>...` | Old layout (label / key / filename / private tracks) to the TRACK_ID layout; finds TRACK_PATH by file name inside the given server folders; drops old Overlay rows. |

`tabs.tsv` = `n<TAB>gid<TAB>name` per tab; tab files are `<n:02d>_<gid>.tsv`.
Sheet rule: no DNA or gene-model rows for MOOP's own gene sets (MOOP makes those tracks); keep rows only for older sets that are not in MOOP.
JBrowse trackId = md5(TRACK_PATH): two TRACK_IDs on one file collide (open item); the workaround used for Montipora is a hard-linked second file name.
