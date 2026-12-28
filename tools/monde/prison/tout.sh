#!/bin/bash
# tout.sh res spp vspp [lots...] : cuit les lots à la suite, journal dans $LOG
cd "$(dirname "$0")"; R=$1;S=$2;V=$3;shift 3; for m in ${@:-tour enceinte bloc nord sudest admin sous_sol}; do echo "== $m $(date +%T)"; python3 -u faire.py $m cuire $R $S $V 2>&1 | grep --line-buffered -v -i baking ; done; echo FIN
