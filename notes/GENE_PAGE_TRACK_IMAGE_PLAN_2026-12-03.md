# Gene page: a genome-browser picture of chosen tracks (ChIP, methylation, ATAC) — plan, 2026-12-03

**Asked by Sofia (12-03):** "when you expand the card you see the image", a config saying which tracks go in it,
fixed heights, a link to the genome browser with those tracks open, and the install handled like the JBrowse CLI.
**Status:** plan agreed in outline; nothing built. Mockup was `tmp/epi/bra.png` (deleted after review).

## What was proven on 12-03

- `@jbrowse/img` 4.3.0 (`jb2export`) draws real NV2 tracks to SVG/PNG from the command line, reading the
  tracks server's bigWigs through signed `tracks.php?file=…&token=…` addresses (`generateTrackToken()`, 1 h).
- Mockup: Brachyury (NV2g010624000.1, chr2:156,949-171,411) with RNA, H3K4me3 x3 stages, Pol II, H3K27ac, p300,
  H3K4me1, H3K36me3, input, methylation. Biology read cleanly: promoter active at gastrula + planula, not adult;
  Pol II at the TSS; H3K36me3 over the body; two p300 peaks upstream (candidate enhancers).
- **Cost per render (12 tracks, 14.5 kb):** 3.3-3.7 s, 200-320 MB RAM.
- ⚠️ **CORRECTED 12-04: `--jitless` does NOT work.** It switches WebAssembly off, and JBrowse 4.3 decodes
  bigWig (@gmod/bbi), bgzip (@gmod/bgzf-filehandle) and Node's fetch (undici) with WebAssembly: every track
  draws "Error: fetch failed", exit status 0. The 12-03 "--jitless not slower" figure timed error pictures.
  Measured 12-04, one NV2 H3K4me3 bigWig at Brachyury: no flag = signal, 4.0 s, 370 MB; --jitless = error box.
  `--wasm-jitless` is not compiled into Node release builds. => drawing runs in the moop-jbimg service.
- ⚠️ A failed track is drawn as red "Error: ..." text CONTAINING ITS SIGNED URL (token included) -- "the SVG
  holds no URLs" is only true when every track succeeds. The worker refuses any picture with drawn errors.
  Output: SVG 300 KB (crisp, zoomable), PNG 167 KB.
- Config must be passed as `--config` + `--session` (the README's `--configtracks` does not exist in 4.3).

## Problems the mockup exposed (must be solved, not just drawn)

1. **Heights (Sofia: "we need to set the heights").** Each track autoscaled on its own: adult H3K4me3 (max 0.35)
   looked as tall as gastrula (max 4). Every track in the config gets a FIXED y-range (`minmax:0:N`), the same
   on every gene, so a tall bump means the same thing on every page. Tracks of one mark share one N.
   Admin helper later: suggest N from the bigWig (e.g. a high percentile via `bigWigSummary`, already installed).
2. **Replicates:** one replicate per mark drawn; H3K27ac rep 1 is sparse. Prefer the existing grouped (combo)
   tracks or one pooled bigWig from compute. Check jb2export draws MultiQuantitativeTrack before relying on it.
3. **Methylation:** 1 of 5 runs drawn; nearly empty. Without coverage, 0% and "no reads" look identical. Needs
   compute: pool the 5 runs (probably one adult sample -- check SRA), and a coverage track or a min-coverage mask.
   Also confirm whether the Bismark bigWigs hold % methylation (looks like it: one CpG at 100).
4. **Gaps:** all tracks blank ~167 kb (assembly gap / unmappable). Fine in a browser; the (i) should say blank
   across every track = no data, not "closed".

## Design

**Card:** "Chromatin and methylation" on the gene page, CLOSED by default (feedback: closed cards, no sidebar).
**Drawn only when a visitor asks (Sofia 12-03):** never generated for every gene ahead of time. If the image is
already cached it shows as soon as the card opens; if not, the card shows a **Show picture** button, and pressing
it draws it (spinner: "Drawing from the genome browser... a few seconds") and caches it for everyone after.
Under the image: **Open in genome browser** (`jbrowse2.php?organism=&assembly=&loc=&tracks=id1,id2,...` --
`&tracks=` already supported, js/modules/jbrowse2-browser.js:44), **Download SVG**, and an (i) explaining each
mark in plain words (active promoter, enhancer, transcribed body, methylation, input = control).
Region: the gene +/- 2 kb (setting), minimum ~5 kb so a short gene is readable.

**Config (site data, per assembly):** `metadata/gene_page_tracks.json`, edited on Admin -> Manage JBrowse (new
tab). Per assembly: ordered list of `{trackId, label, colour, height_px, max}`; flank; on/off. Only tracks that
exist in that assembly's JBrowse config. **v1: PUBLIC tracks only** -> one cached image serves everyone and no
per-user access logic in the renderer. (Later: per-access-tier images if collaborator-only tracks are wanted.)
Colours by MEANING, fixed site-wide (data colours, not themed): active marks green, enhancer marks amber/brown,
transcription blue, repressive red/purple, input grey, methylation purple.

**Renderer:** `api/gene_track_image.php?organism=&assembly=&gene=` (tool_init; access checked: gene set visible).
- Cache: `{cache_path}/gene_track_images/{org}/{asm}/{confighash}/{gene}.svg`. The hash covers the config AND
  the referenced track definitions, so a sheet edit (e.g. the H3K26me3 -> H3K36me3 typo fix) makes new images.
- Miss: build a temp config with signed URLs (never written into the cache or the SVG -- checked 12-03: the SVG
  holds no URLs), run `jb2export` with a timeout (20 s), verify output, rename into place.
- **Concurrency limit**: at most 2 renders at once (flock slots, the blast_queue.php design -- queues must never
  get stuck: bounded wait, then "busy, try again"). 200-320 MB each.
- Add the endpoint to `rate_limit_heavy` (site_config default) + `moop_monitor_class()` (CLAUDE.md security table).
- Temp dir explicit (php-fpm PrivateTmp). Housekeeping: prune the cache (age/size) like other caches.
- Optional CLI `scripts/prewarm_gene_track_images.php` for featured genes.

**Install — BUILT 12-04 (step 1):** one bundle (`scripts/build_jbrowse_cli.sh`: Node LTS + @jbrowse/cli +
@jbrowse/img, versions = jbrowse2/version.txt; TMPDIR + npm cache inside the build dir since /tmp is noexec;
canvas prebuilt binary via npm's normal install) + `sudo scripts/install_jbrowse_cli.sh` (CLI as before;
`/usr/local/bin/jb2export` for shells; worker `/usr/local/lib/jbrowse-cli/moop/jbimg_worker.mjs`;
`/etc/moop-jbimg.json` lists every site's queue + readable roots; `moop-jbimg.path` (PathExistsGlob
`{cache}/jbimg-queue/*.req`) starts `moop-jbimg.service` (oneshot, User=apache, sandboxed, MemoryMax 1.5G,
drains the queues one at a time). Chosen 12-04 over `httpd_execmem on` (Sofia). PHP side: `lib/jbimg.php`
`moop_jbimg_render($req, $wait)` -- queue limit 6, waits, withdraws on timeout. Concurrency is therefore 1 per
host (not 2 flock slots as planned). setup-check: release alignment + draws a bgzip GFF test picture end to end.
Docs: README step 9 + Updating, INSTALL.md, UPGRADING.md step 6, CLAUDE.md install list + §11.

## Build order

1. Install scripts + setup-check (nothing visible yet). 2. Config file + admin tab (track picker, heights).
3. Endpoint + cache + concurrency. 4. Gene page card + (i) + link out + download. 5. Ask compute: pooled
replicates/methylation + coverage, bigWig units; ATAC alignments into the track pipeline.
