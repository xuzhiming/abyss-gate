#!/bin/zsh
cd "${0:A:h}/.."
mkdir -p assets build/config build/extensions
export BLENDER_USER_CONFIG="$PWD/build/config" BLENDER_USER_EXTENSIONS="$PWD/build/extensions"
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup 沉渊之眼.blend -t 6 --python-exit-code 1 -P preview/mesh.py
