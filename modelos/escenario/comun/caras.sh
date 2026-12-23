#!/bin/bash
# Pasa comprobar_caras.py a los GLB que se le den, en cuatro procesos, y ensena solo lo que falla. Con --suelo delante, solo se mira desde arriba.
S=; [ "$1" = --suelo ] && { S=$1; shift; }
F=$(realpath -e "$@") || exit 2; cd "$(dirname "$0")/../../.."; T=$(mktemp -d); for i in 0 1 2 3; do (echo "$F" | awk "NR%4==$i" | xargs -r python3 modelos/comprobar_caras.py $S >$T/$i 2>/dev/null) & done; wait
N=$(grep -h '% del reves' $T/* | wc -l); echo "$N de $(echo "$F" | wc -l) revisados"; if [ $N != $(echo "$F" | wc -l) ] || grep -hE '^[^:]+: ([1-9]|[0-9]{2,})\.[0-9]+% del' $T/*; then echo 'HAY CARAS DEL REVES'; exit 1; else echo CORRECTO; fi
