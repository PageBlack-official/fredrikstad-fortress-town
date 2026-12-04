#!/bin/sh
# Publiserer ut/lest/index.html til GitHub Pages under lest/ (Vegars ja 29.11 22:33).
# Rører bare lest/. Vanlig commit oppå gh-pages, ingen force-push. Bare tegningen går ut, aldri gatebildene.
cd "$HOME/sot-maskin/gemini-ligner" || exit 1
[ -s ut/lest/index.html ] || { echo "MANGLER ut/lest/index.html"; exit 1; }
while pgrep -f lest-bygg.py >/dev/null; do sleep 3; done
PUSH=origin; git remote get-url pages >/dev/null 2>&1 && PUSH=pages
git fetch -q "$PUSH" gh-pages || { echo "FETCH FEILET"; exit 1; }
REF=$(git rev-parse FETCH_HEAD)
HASH=$(git rev-parse --short=7 HEAD)
SRC="$PWD/ut/lest/index.html"
TMP=$(mktemp -d /tmp/lest-pub.XXXXXX)
GREN="lest-pub-$$"
git worktree add -q --detach "$TMP" "$REF" || { echo "WORKTREE FEILET"; exit 1; }
(
  cd "$TMP" || exit 1
  git checkout -q -B "$GREN" "$REF" || exit 1
  mkdir -p lest
  cp "$SRC" lest/index.html
  [ -f .nojekyll ] || touch .nojekyll
  git add -A lest .nojekyll
  if git diff --cached --quiet; then
    echo "INGEN ENDRING $(date '+%d.%m %H:%M:%S')"
  else
    git commit -q -m "lest: utgave lest fra gatebilder, kilde $HASH, $(date '+%Y-%m-%d %H:%M')" \
      -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WG8cVCUCzpepiU2CDn3vT2" || exit 1
    git push -q "$PUSH" "$GREN:gh-pages" || { echo "PUSH FEILET"; exit 1; }
    echo "PUBLISERT $(git rev-parse --short=7 HEAD) $(date '+%d.%m %H:%M:%S') $(wc -c < lest/index.html) byte"
  fi
)
RC=$?
git worktree remove --force "$TMP" 2>/dev/null
git branch -q -D "$GREN" 2>/dev/null || true
exit $RC
