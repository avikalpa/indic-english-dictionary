#!/bin/sh
# Write the signed list an e-reader reads to keep this dictionary current.
#
#   tools/update_list.sh ARCHIVE URL VERSION KEY OUTDIR
#
# Writes OUTDIR/manifest.txt and OUTDIR/manifest.txt.sig. The reader checks the signature against the public key it was
# set up with, then the archive's size and checksum. The serial only rises, so an older list cannot be sent again.
set -eu
archive=$1; url=$2; version=$3; key=$4; out=$5
name=indic-english
[ -r "$key" ] || { echo "cannot read the signing key" >&2; exit 1; }
cat > "$out/manifest.txt" <<END
format=1
serial=$(date +%s)
components=$name
$name.version=$version
$name.url=$url
$name.sha256=$(sha256sum "$archive" | cut -c1-64)
$name.size=$(wc -c < "$archive" | tr -d ' ')
$name.dest=.adds/koreader/data/dict
$name.top=$name
$name.needs_home=1
END
openssl dgst -sha256 -sign "$key" -out "$out/manifest.txt.sig" "$out/manifest.txt"
openssl ec -in "$key" -pubout -out "$out/pubkey.pem" 2>/dev/null
openssl dgst -sha256 -verify "$out/pubkey.pem" -signature "$out/manifest.txt.sig" "$out/manifest.txt" > /dev/null ||
  { echo "the list does not verify" >&2; exit 1; }
