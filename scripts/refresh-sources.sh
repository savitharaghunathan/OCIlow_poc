#!/bin/sh
# Fetch the initiative at one immutable commit and capture the live issue separately.
set -eu
cd "$(dirname "$0")/.."
repo=cncf/toc
folder=tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop
sha=$(gh api "repos/$repo/commits/main" --jq '.sha')
printf '%s\n' "$sha" | grep -Eq '^[0-9a-f]{40}$' || { echo "Invalid commit ID" >&2; exit 1; }
mkdir -p docs/research/upstream
tmp=$(mktemp -d docs/research/upstream/.fetch.XXXXXX)
trap 'rm -rf "$tmp"' EXIT
gh api "repos/$repo/contents/$folder?ref=$sha" --jq '.[].name' > "$tmp/files.txt"
for file in README.md annotations.md; do
    gh api "repos/$repo/contents/$folder/$file?ref=$sha" -H 'Accept: application/vnd.github.raw+json' > "$tmp/$file"
    test -s "$tmp/$file"
done
gh issue view 1740 --repo "$repo" --json url,title,state,updatedAt,body,comments > "$tmp/issue-1740.json"
test -s "$tmp/issue-1740.json"
printf 'https://github.com/%s/tree/%s/%s\n' "$repo" "$sha" "$folder" > "$tmp/source.txt"
dest="docs/research/upstream/$(date -u +%Y%m%dT%H%M%SZ)-$sha"
test ! -e "$dest"
mv "$tmp" "$dest"
trap - EXIT
printf 'Saved %s\n' "$dest"
