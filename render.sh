#!/bin/zsh
cd "${0:A:h}"
mkdir -p build/config build/extensions views
export BLENDER_USER_CONFIG="$PWD/build/config" BLENDER_USER_EXTENSIONS="$PWD/build/extensions"
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 9 --python-exit-code 1 -P abyss.py -- "$@"
