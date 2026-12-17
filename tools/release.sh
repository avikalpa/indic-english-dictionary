#!/bin/sh
# Send the dictionary as it stands now to every place it is read. Run it from a timer while drafting goes on.
#
#   tools/release.sh             each target when it is due
#   tools/release.sh --now       every target now, if anything changed
#
# Settings come from ~/.config/indic-dictionary/release.env (or $RELEASE_ENV); an empty one switches its target off:
#   GOLDENDICT_DIR=$HOME/dict/indic-english          every run in which entries changed
#   KOREADER_TARGETS="phone:/sdcard/koreader/data/dict"   ssh host:folder, space separated
#   KOREADER_HOURS=6                                 at most this often
#   KOBO_CHANNEL=/path/to/kobo-private-stack         a clone used for nothing else: it is reset to its remote
#   KOBO_KEY=/path/to/channel-signing.pem
#   KOBO_HOURS=12
#   COMMIT_HOURS=2                                   commit and push the drafts; 0 = never
#
# An unreachable device is not an error: it is tried again on the next run. A release with noticeably fewer entries
# than the one before it is refused, because drafting only ever adds.
set -eu
cd "$(dirname "$0")/.."
root=$(pwd)
. "${RELEASE_ENV:-$HOME/.config/indic-dictionary/release.env}"
state=${XDG_STATE_HOME:-$HOME/.local/state}/indic-dictionary
mkdir -p "$state"
exec 9> "$state/lock"
flock -n 9 || { echo "another release is running"; exit 0; }
now=0; [ "${1:-}" = --now ] && now=1
failed=0

# due NAME HOURS: has it been that long since NAME last succeeded?
due() { [ $now = 1 ] || [ $(($(date +%s) - $(cat "$state/$1.time" 2>/dev/null || echo 0))) -ge $(($2 * 3600 - 300)) ]; }
done_() { date +%s > "$state/$1.time"; echo "$sum" > "$state/$1.sum"; }
changed() { [ "$(cat "$state/$1.sum" 2>/dev/null)" != "$sum" ]; }

work=$(mktemp -d "$state/work.XXXXXX")
trap 'rm -rf "$work"' EXIT INT TERM
name=indic-english
# batches/easy-*.jsonl hold the common words, written separately from the ranked batches
python3 tools/build_stardict.py "$work/plain" batches/[0-9]*[0-9].jsonl batches/extra.jsonl \
    $(find batches -maxdepth 1 -name 'easy-[0-9]*.jsonl' | sort)
count=$(sed -n 's/^wordcount=//p' "$work/plain/$name.ifo")
last=$(cat "$state/count" 2>/dev/null || echo 0)
[ "$count" -ge $((last * 98 / 100)) ] || { echo "refused: $count entries, the last release had $last" >&2; exit 1; }
echo "$count" > "$state/count"
sum=$(cat "$work/plain/$name.dict" "$work/plain/$name.syn" "$work/plain/$name.css" | sha256sum | cut -c1-64)
version=$(date +%Y%m%d-%H%M)-$count

if [ -n "${GOLDENDICT_DIR:-}" ] && changed goldendict; then
  tools/install.sh "$work/plain" --goldendict "$GOLDENDICT_DIR" && done_ goldendict || failed=1
fi

# the e-reader copy: the same files with the text compressed (about a quarter of the size)
compact() {
  [ -d "$work/$name" ] && return 0
  cp -r "$work/plain" "$work/$name"
  python3 tools/dictzip.py "$work/$name/$name.dict"
  rm "$work/$name/$name.dict"
}

for t in ${KOREADER_TARGETS:-}; do
  host=${t%%:*}
  if changed "$host" && due "$host" "${KOREADER_HOURS:-6}"; then
    if timeout 20 ssh -n "$host" true 2>/dev/null; then
      compact
      KOREADER_DICT=${t#*:} tools/install.sh "$work/$name" --koreader "$host" && done_ "$host" || failed=1
    else
      echo "$host: not reachable, will try again"
    fi
  fi
done

if [ "${COMMIT_HOURS:-0}" -gt 0 ] && due commit "$COMMIT_HOURS"; then
  git add -A batches words/easy.txt words/easy.seen
  git diff --cached --quiet -- batches words/easy.txt words/easy.seen ||
    git commit -q -m "Drafts: $count entries so far" -- batches words/easy.txt words/easy.seen
  # never rebase here: the drafter is appending to these files
  if git push -q; then done_ commit; else echo "push refused: pull by hand while drafting is stopped" >&2; failed=1; fi
fi

# The Kobo fetches by itself when its Wi-Fi comes on. The archive goes on a one-commit branch, replaced each time, so
# the repository does not grow; the signed manifest in the channel repository pins its checksum.
if [ -n "${KOBO_CHANNEL:-}" ] && changed kobo && due kobo "${KOBO_HOURS:-12}"; then
  compact
  # not "( ... ) && x": the shell ignores set -e there, and a failed upload must stop the manifest from being signed
  set +e
  (
    set -e
    remote=$(git remote get-url origin)
    raw=$(echo "$remote" | sed 's#^https://github.com/#https://raw.githubusercontent.com/#; s#\.git$##')/downloads
    mkdir -p "$state/downloads"
    tar --sort=name --owner=0 --group=0 --numeric-owner -C "$work" -czf "$state/downloads/$name-$version.tar.gz" "$name"
    # keep the previous archive: a manifest cached on the way may still name it
    ls -t "$state/downloads/$name"-*.tar.gz | tail -n +3 | xargs -r rm -f
    git init -q -b downloads "$work/branch"
    cp "$state/downloads/$name"-*.tar.gz "$work/branch/"
    echo "Built dictionary files, replaced at every release. Source and instructions are on the main branch." > "$work/branch/README.md"
    hooks=$(git rev-parse --path-format=absolute --git-path hooks)
    (cd "$work/branch" && git config core.hooksPath "$hooks" && git add . && git commit -q -m "Dictionary files, $count entries" &&
      git push -q -f "$remote" downloads)
    f=$state/downloads/$name-$version.tar.gz
    cd "$KOBO_CHANNEL"
    git fetch -q && git reset -q --hard '@{u}'
    bash build/make-channel.sh --name "$name" --version "$version" --dest .adds/koreader/data/dict --out channel \
      --key "$KOBO_KEY" --external-url "$raw/$name-$version.tar.gz" --external-sha256 "$(sha256sum "$f" | cut -c1-64)" \
      --external-size "$(wc -c < "$f")" --external-top "$name" --needs-home
    git commit -q -m "Channel: dictionary with $count entries" \
      -m "Points the signed manifest at the current build of the Indic-English dictionary, which is still being drafted. Only the address, size and checksum of that component change." -- channel
    git push -q
  )
  if [ $? = 0 ]; then done_ kobo; else failed=1; fi
  set -e
fi
echo "$version: done"
exit $failed
