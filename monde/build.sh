#!/bin/sh
cd "$(dirname "$0")"; E=${1:-main}
node -e "const f=require('fs'),d='assets/pack/';const L=f.readdirSync(d).filter(n=>n.endsWith('.json')&&!/^(x_|index|terrain|nature|objets|anciens|essai|nav)/.test(n)).map(n=>n.slice(0,-5)).filter(n=>{try{return JSON.parse(f.readFileSync(d+n+'.json')).lots&&f.existsSync(d+n+'.bin')}catch(e){return false}});f.writeFileSync(d+'index.json',JSON.stringify({lots:L,nature:f.existsSync(d+'nature.json')}))"
npx esbuild src/$E.js --bundle --minify --format=iife --target=chrome80 --outfile=www/$([ $E = main ] && echo game || echo $E).js --log-level=warning
