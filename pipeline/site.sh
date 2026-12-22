#!/bin/sh
# Rebuild the gh-pages branch (the GitHub Pages website) from the committed viewer/ folder.
# Usage: sh pipeline/site.sh && git push origin gh-pages
set -e
cd "$(git rev-parse --show-toplevel)"
empty=$(git hash-object -w --stdin </dev/null)
tree=$( { git ls-tree HEAD:viewer; printf '100644 blob %s\t.nojekyll\n' "$empty"; } | git mktree)
parent=$(git rev-parse -q --verify refs/heads/gh-pages || true)
commit=$(git commit-tree "$tree" ${parent:+-p "$parent"} -m "Update website from $(git rev-parse --short HEAD)

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012qFwSJBqkkKMs5QqFXzx9Y")
git update-ref refs/heads/gh-pages "$commit"
echo "gh-pages -> $commit"
