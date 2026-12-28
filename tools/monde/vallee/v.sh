#!/bin/bash
# v.sh '<options>' '<vues>' : captures puis planche des noms
cd $(dirname $0); node vue/shot.js "$1" "$2" && ./planche.sh $(echo "$2" | grep -o '"n":"[^"]*"' | sed 's/"n":"//;s/"//')
