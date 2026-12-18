set -euo pipefail
co=${COLAB_BIN:?}
test ! -e runs/delay.json
python3 - <<'PY' | "$co" exec -s gf-ri4 --timeout 480
import base64,pathlib
b=base64.b64encode(pathlib.Path('delay.py').read_bytes())
print(f"os.chdir('/content/ri3');Path('delay.py').write_bytes(base64.b64decode({b!r}));import delay;delay.run()")
PY
"$co" download -s gf-ri4 /content/ri3/delay.json runs/delay.json
