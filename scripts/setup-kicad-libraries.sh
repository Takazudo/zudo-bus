#!/bin/sh
# Install KiCad's stock global library tables for headless use (kicad-cli does not create them).
# The board uses stock MountingHole, TestPoint and Package_TO_SOT_SMD footprints, so DRC
# reports lib_footprint_issues on a clean machine without these tables.
set -eu
template=${KICAD_TEMPLATE_DIR:-/usr/share/kicad/template}
config=${KICAD_CONFIG_HOME:-$HOME/.config/kicad}/10.0
mkdir -p "$config"
for table in fp-lib-table sym-lib-table; do
  if [ ! -f "$config/$table" ]; then
    cp "$template/$table" "$config/$table"
    echo "Installed $config/$table"
  fi
done
