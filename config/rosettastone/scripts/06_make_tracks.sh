#!/bin/bash
# Step 06: JBrowse tracks of the RosettaStone alignments, plus rows for the track sheet.
#
#   06_make_tracks.sh -c rosettastone.conf
#
# Reads  $OUT_DIR/alignments/<ref>/<set>.sam (step 02, whole transcripts, primary alignment each)
#        $OUT_DIR/probe_alignments/<ref>/<set>.psl (step 02a, every pblat hit >= 95% identity)
# Writes $OUT_DIR/tracks/<Org>/<assembly>/<ref gene set>/gff/rosettastone/<set>.gff3.gz (+ .tbi, or .csi when a sequence is over 512 Mb)
#          -- the tracks server's own layout, so the whole folder is copied over as is
#        $OUT_DIR/tracks/<Org>.<assembly>.track_sheet_rows.tsv  one row per track, sheet columns
#        $OUT_DIR/tracks/COPY_TO_TRACKS_SERVER.txt              the rsync command
#
# Sets left out per reference: a MOOP gene set on the reference's own assembly (it has its own gene
# track there). Everything else is kept: other assemblies' gene sets, transcriptomes, ESTs, probes.
# Config (all optional):
#   TRACK_CATEGORY   sheet CATEGORY       default "RosettaStone Mapping"
#   TRACK_ACCESS     sheet ACCESS         default ADMIN (Sofia changes it when the tracks may be seen)
#   TRACK_ANALYST    sheet analyst        default SMR
#   TRACK_URL_BASE   TRACK_PATH prefix    default https://tracks.stowers.org:8080/moop/data/tracks
#   TRACK_SERVER     rsync destination    default tracks:/var/www/privatehtml/moop/data/tracks
#   TRACK_MODULES    modules for bgzip/tabix when not on PATH   default htslib/1.23.1
# Methods: README.md "Tracks (step 06)".
set -euo pipefail
source "$(dirname "$0")/lib.sh"
parse_common_args "$@"
load_config "$CONF"
load_modules
if ! command -v bgzip >/dev/null || ! command -v tabix >/dev/null; then
    # shellcheck disable=SC2086
    type module >/dev/null 2>&1 && module load ${TRACK_MODULES:-htslib/1.23.1}
fi
need python3 bgzip tabix

ORG=${CROSSWALK_ORGANISM:-$(basename "$SPECIES_DIR")}
CATEGORY=${TRACK_CATEGORY:-RosettaStone Mapping}
ACCESS=${TRACK_ACCESS:-ADMIN}
ANALYST=${TRACK_ANALYST:-SMR}
URL_BASE=${TRACK_URL_BASE:-https://tracks.stowers.org:8080/moop/data/tracks}
SERVER=${TRACK_SERVER:-tracks:/var/www/privatehtml/moop/data/tracks}
CONV=$RS_HOME/scripts/alignments_to_track_gff3.py
T=$OUT_DIR/tracks
MONTH=$(date '+%Y-%B')
MM2=$(minimap2 --version 2>/dev/null || echo '?')
HEADER=$'TRACK_ID\tNAME\ttechnique\tCATEGORY\tinstitute\tsource\texperiment\tdevelopmental-stage\ttissue\tcondition\tsummary\tcitation\tproject\taccession\tdate\tanalyst\tSCIPRJ\tACCESS\tbiosample\tNGS_file\tMLONG\tFILENAME\tTRACK_PATH\tASSEMBLY_1\tASSEMBLY_2\tBED1_PATH\tBED2_PATH\tMAF'
mkdir -p "$T"
rm -f "$T"/*.track_sheet_rows.tsv.tmp

# track IN KIND SET ASM GS DIR: build DIR/SET.gff3.gz from IN (sam|psl) when stale; add its sheet row
track() {
    local in=$1 kind=$2 set=$3 asm=$4 gs=$5 dir=$6
    local out=$dir/$set.gff3.gz rows=$T/$ORG.$asm.track_sheet_rows.tsv.tmp rel summary name
    mkdir -p "$dir"
    if ! uptodate "$out" "$in" "$CONV" || { [ ! -s "$out.tbi" ] && [ ! -s "$out.csi" ]; }; then
        log "$asm/$gs $set: track"
        python3 "$CONV" "--$kind" "$in" --set "$set" > "$dir/$set.tmp.gff3"
        { grep '^#' "$dir/$set.tmp.gff3"; grep -v '^#' "$dir/$set.tmp.gff3" | LC_ALL=C sort -t$'\t' -k1,1 -k4,4n -s; } \
            | bgzip -c > "$dir/$set.tmp.gff3.gz"
        rm -f "$dir/$set.tmp.gff3"
        # .tbi holds positions up to 2^29 (512 Mb); a longer sequence (tammar chr1, 758 Mb) needs a CSI index
        if tabix -f -p gff "$dir/$set.tmp.gff3.gz" 2>/dev/null; then
            mv -f "$dir/$set.tmp.gff3.gz.tbi" "$out.tbi"; rm -f "$out.csi"
        else
            log "$asm/$gs $set: a sequence is longer than a .tbi index allows; writing a .csi index"
            tabix -f -C -p gff "$dir/$set.tmp.gff3.gz" || die "tabix -C failed on $dir/$set.tmp.gff3.gz"
            mv -f "$dir/$set.tmp.gff3.gz.csi" "$out.csi"; rm -f "$out.tbi"
        fi
        finish "$dir/$set.tmp.gff3.gz" "$out"
    fi
    rel=$ORG/$asm/$gs/gff/rosettastone/$set.gff3.gz
    if [ "$kind" = sam ]; then
        name="$set (RosettaStone mapping)"
        summary="Sequences of $set aligned to the $asm genome with minimap2 $MM2 (-ax splice:hq, splice junctions from the $gs gene models); whole sequences, primary alignment of each; no identity cut (identity and coverage are given on each feature). Made by the RosettaStone crosswalk pipeline, which links these sequences to $gs genes."
    else
        name="$set probes (RosettaStone mapping)"
        summary="Probes of $set aligned to the $asm genome with pblat (minIdentity 95, minScore 30); every hit kept. Made by the RosettaStone crosswalk pipeline, which links these probes to $gs genes."
    fi
    [ -s "$rows" ] || printf '%s\n' "$HEADER" > "$rows"
    # columns as in HEADER: TRACK_ID NAME technique CATEGORY institute source experiment
    # dev-stage tissue condition summary citation project accession date analyst SCIPRJ ACCESS
    # biosample NGS_file MLONG FILENAME TRACK_PATH ASSEMBLY_1 ASSEMBLY_2 BED1_PATH BED2_PATH MAF
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t\t\t\t%s\t\t\t\t%s\t%s\t\t%s\t\t\t\t%s\t%s\t\t\t\t\t\n' \
        "rosettastone_${gs}_$set" "$name" "Sequence" "$CATEGORY" "SIMR" "$set" "RosettaStone mapping" \
        "$summary" "$MONTH" "$ANALYST" "$ACCESS" "$set.gff3.gz" "$URL_BASE/$rel" >> "$rows"
}

n=0
for ref in "${REF_NAMES[@]}"; do
    genome_dir=$(dirname "${REF_GENOME[$ref]}")
    gsdir=$(dirname "${REF_ANNOT[$ref]}")
    asm=$(basename "$genome_dir"); gs=$(basename "$gsdir")
    [ "$(dirname "$gsdir")" = "$genome_dir" ] \
        || die "$ref: gene models $gsdir are not under the genome's folder $genome_dir (need <assembly>/<gene set>/)"
    dir=$T/$ORG/$asm/$gs/gff/rosettastone
    for set in "${QUERY_NAMES[@]}"; do
        q=${QUERY_FASTA[$set]}
        [[ "$q" == "$genome_dir"/* ]] && continue      # a gene set on this assembly: has its own track
        sam=$OUT_DIR/alignments/$ref/$set.sam
        [ -s "$sam" ] || { log "$ref $set: no $sam (run step 02); no track"; continue; }
        track "$sam" sam "$set" "$asm" "$gs" "$dir"; n=$((n + 1))
    done
    for set in "${PROBE_NAMES[@]}"; do
        psl=$OUT_DIR/probe_alignments/$ref/$set.psl
        [ -s "$psl" ] || { log "$ref $set: no $psl (run step 02a); no track"; continue; }
        track "$psl" psl "$set" "$asm" "$gs" "$dir"; n=$((n + 1))
    done
done
for f in "$T"/*.track_sheet_rows.tsv.tmp; do
    [ -e "$f" ] && finish "$f" "${f%.tmp}"
done
cat > "$T/COPY_TO_TRACKS_SERVER.txt" <<EOF
# Copy the $ORG RosettaStone tracks to the tracks server (from a host that can reach it), then paste
# the rows of $T/$ORG.<assembly>.track_sheet_rows.tsv into the organism's tab of the track sheet
# (ACCESS $ACCESS) and resync JBrowse.
rsync -av --chmod=Du=rwx,Dg=rwxs,Do=rx,Fu=rw,Fg=rw,Fo=r "$T/$ORG/" "$SERVER/$ORG/"
EOF
log "step 06 done: $n track(s) in $T ($(ls "$T"/*.track_sheet_rows.tsv 2>/dev/null | wc -l) sheet file(s))"
