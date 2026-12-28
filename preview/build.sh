#!/bin/zsh
set -eu
cd "${0:A:h}/.."
mkdir -p assets
zsh preview/export.sh
for file in views/*.png; do
  magick "$file" -sampling-factor 4:4:4 -quality 95 "assets/${file:t:r}.jpg"
  magick "$file" -resize 240x180 -quality 82 "assets/${file:t:r}-tn.jpg"
done
magick 沉渊之眼·四视图.jpg -quality 88 assets/sheet.jpg
magick 沉渊之眼·入口立面.jpg -quality 91 assets/elevation.jpg
for key in sheet elevation; do
  magick "assets/$key.jpg" -resize 240x180 -quality 84 "assets/$key-tn.jpg"
done
zsh preview/bundle.sh
