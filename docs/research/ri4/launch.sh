set -euo pipefail
co=${COLAB_BIN:?}
split=$1
shift
python3 transfer.py "$split" "$@" | "$co" exec -s gf-ri4 --timeout 90
for mode in "$@"; do
 file="$split-$mode.json"
 test ! -e "runs/$file"
 printf "os.chdir('/content/ri3'); engine.run('%s','%s')\n" "$split" "$mode"| "$co" exec -s gf-ri4 --timeout 240
 "$co" download -s gf-ri4 "/content/ri3/$file" "runs/$file"
done
