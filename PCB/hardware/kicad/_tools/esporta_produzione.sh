#!/bin/bash
# Export Gerber, drill, JLCPCB BOM/CPL, schematic PDF and previews for one board.
# Usage: bash _tools/esporta_produzione.sh <OVMS_Mainboard|OVMS_Modem> <output folder> <easyeda dir> [hand-soldered refs]
set -e
B=$1; P=$2; EDA=$3; EXTRA=$4
KC="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
mkdir -p "$P/gerber"
"$KC" pcb export gerbers -o "$P/gerber/" -l F.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --no-protel-ext --subtract-soldermask "$B/$B.kicad_pcb"
"$KC" pcb export drill -o "$P/gerber/" --format excellon --excellon-separate-th --generate-map --map-format gerberx2 "$B/$B.kicad_pcb"
(cd "$P/gerber" && python -c "import zipfile,glob,os;z=zipfile.ZipFile('../${B}_gerber_JLCPCB.zip','w',zipfile.ZIP_DEFLATED);[z.write(f) for f in sorted(glob.glob('*')) if 'drl_map' not in f];z.close()")
python _tools/gen_jlc.py "$B/$B.kicad_pcb" "_tools/lcsc_$B.csv" "$EDA" "$P/$B" "$EXTRA"
"$KC" sch export pdf -o "$P/${B}_schematico.pdf" "$B/$B.kicad_sch"
"$KC" pcb render -o "$P/anteprima_top.png" --side top --quality high -w 2400 "$B/$B.kicad_pcb" || true
"$KC" pcb render -o "$P/anteprima_bottom.png" --side bottom --quality high -w 2400 "$B/$B.kicad_pcb" || true
