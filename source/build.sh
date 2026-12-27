#!/bin/sh
# Renders the page from nothing: Blender 5.1, and Python with numpy, scipy and Pillow. About a minute on an M3 Max.
set -e
cd "$(dirname "$0")"
mkdir -p r settings
python3 coin.py
one() {
  # an own settings folder, because the script resets Blender to its factory settings
  BLENDER_USER_RESOURCES="$PWD/settings" "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --python-exit-code 1 -P scene.py -- cam=$1 tag=$1 scale=1 spp=200 >r/$1.log 2>&1 &&
  python3 comp.py $1 && python3 cut.py $1
}
one desk & a=$!
one phone & b=$!
wait $a
wait $b
rm -rf r settings __pycache__
