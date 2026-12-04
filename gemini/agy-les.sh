#!/bin/sh
# Antigravity leser ett fasadebilde og svarer etter skjema.json. Bruk: sh agy-les.sh <bildefil i bilder/> [modell]
export PATH="$HOME/.local/bin:$PATH"
cd "$(dirname "$0")"
B="$1"; M="$2"
P="Se pa bildefila bilder/$B. Den viser en husfasade fotografert fra gata. Fyll ut skjemaet for huset midt i bildet: etasjer, vinduer_per_etasje (nederste etasje forst, bare vinduer i veggen), vinduer_i_taket (arker og takvinduer), dorer, veggfarge_rgb, takform (ett av: sal, valm, halvvalm, pult, mansard, flatt, ukjent), usikkert (korte stikkord om det du ikke ser tydelig). Tell bare det du faktisk ser. Ikke endre noen filer."
if [ -n "$M" ]; then set -- --model "$M"; else set --; fi
agy -p "$P" --output-format json --json-schema skjema.json --print-timeout 3m "$@" < /dev/null
