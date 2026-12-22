#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
target=wp2014-7.pdf
temp=$(mktemp "./${target}.XXXXXX")
trap 'rm -f -- "$temp"' EXIT
curl --fail --silent --show-error --location \
  'https://hit-u.repo.nii.ac.jp/record/2057398/files/wp2014-7.pdf' --output "$temp"
printf '%s  %s\n' '722c21657c3485f6c6d3eb3360b15824c41924b1dc2b75f69d96d714dad9a005' "$temp" | sha256sum --check --status
mv -- "$temp" "$target"
printf 'Verified original working paper at %s/%s\n' "$PWD" "$target"
