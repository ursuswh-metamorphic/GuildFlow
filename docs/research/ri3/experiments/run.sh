#!/usr/bin/env bash
# From RI-3 root. Requires a pre-authorized, dedicated session.
set -euo pipefail
co=${COLAB_BIN:-colab}
part=$1
shift
case "$part" in dev|val|test) ;; *) exit 2;; esac
python3 experiments/pack.py "$part" | "$co" exec -s gf-ri3 --timeout 90
for mode in "$@"; do
 case "$mode" in direct|current|prefix|recent|memory|select|resolve|decompose|hybrid|verify|retrieve|few|full|constrained|joint) ;; *) exit 2;; esac
 out="$part-$mode.json"
 test ! -e "predictions/$out"
 printf "model.run('%s','%s')\n" "$part" "$mode" | "$co" exec -s gf-ri3 --timeout 360
 "$co" download -s gf-ri3 "/content/ri3/$out" "predictions/$out"
done
