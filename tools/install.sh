#!/bin/sh
# Install a built dictionary for testing.
#
#   tools/install.sh BUILD_DIR --goldendict DIR      copy into a folder GoldenDict scans (e.g. ~/dict/indic-english)
#   tools/install.sh BUILD_DIR --koreader SSH_HOST   copy into KOReader's data/dict on an e-reader over ssh
#                                                    (KOREADER_DICT names the folder; the default is a Kobo's)
#
# The KOReader copy is staged next to the target, checked by sha256, and only then moved into place: on the FAT
# file systems e-readers use, overwriting files in place over a flaky link can leave them empty.
set -eu
src=$1; shift
KOREADER_DICT=${KOREADER_DICT:-/mnt/onboard/.adds/koreader/data/dict}
name=indic-english
while [ $# -gt 0 ]; do
  case $1 in
    --goldendict)
      dst=$2; shift 2
      mkdir -p "$dst"
      # renamed into place, so that a running GoldenDict keeps reading the old files until it rescans
      for f in "$src"/$name.*; do cp "$f" "$dst/.incoming" && mv "$dst/.incoming" "$dst/${f##*/}"; done
      echo "goldendict: $(ls "$dst" | wc -l) files in $dst (read at the next start or rescan)";;
    --koreader)
      host=$2; shift 2
      d=$KOREADER_DICT/$name
      ssh "$host" "rm -rf '$d.incoming' && mkdir -p '$d.incoming'"
      (cd "$src" && tar cf - $name.*) | ssh "$host" "cd '$d.incoming' && tar xf - && sync"
      local_sum=$(cd "$src" && sha256sum $name.* | sort)
      remote_sum=$(ssh "$host" "cd '$d.incoming' && sha256sum $name.* | sort")
      [ "$local_sum" = "$remote_sum" ] || { echo "koreader: checksum mismatch, left in $d.incoming" >&2; exit 1; }
      ssh "$host" "rm -rf '$d' && mv '$d.incoming' '$d' && sync"
      echo "koreader: installed to $host:$d (reopen the dictionary pop-up to see changes)";;
    *) echo "unknown option $1" >&2; exit 2;;
  esac
done
