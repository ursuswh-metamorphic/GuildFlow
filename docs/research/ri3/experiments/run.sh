#!/usr/bin/env bash
# From RI-3 root. Requires a pre-authorized, dedicated session.
set -euo pipefail
co=${COLAB_BIN:-colab}
part=$1
shift
case "$part" in dev|val|test) ;; *) exit 2;; esac
if [[ $part == test ]]; then python3 -B experiments/check_lock.py "$@"; fi
python3 experiments/pack.py "$part" | "$co" exec -s gf-ri3b --timeout 90
for mode in "$@"; do
 case "$mode" in
 direct|current|prefix|recent|memory|select|resolve|decompose|hybrid|verify|retrieve|few|full|constrained|joint) module=model ;;
 compact|flat|flatref|flatdemo|flatatom|plain|zero|window|units|relevant|retrieved|resolve2|atoms|combined|gate) module=compact ;;
 *) exit 2;; esac
 out="$part-$mode.json"
 test ! -e "predictions/$out"
 printf "os.chdir('/content/ri3'); %s.run('%s','%s')\n" "$module" "$part" "$mode" | "$co" exec -s gf-ri3b --timeout 360
 "$co" download -s gf-ri3b "/content/ri3/$out" "predictions/$out"
done
