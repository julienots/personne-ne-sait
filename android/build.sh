#!/bin/bash
# Construit l'APK signé sans Gradle : aapt2 -> javac -> d8 -> zipalign -> apksigner
set -euo pipefail
cd "$(dirname "$0")"; B=/opt/android/build-tools/35.0.0; P=/opt/android/platforms/android-35/android.jar; O=out
../monde/build.sh; rm -rf $O; mkdir -p $O/obj $O/dex $O/stage/assets/www
cp ../monde/www/{index.html,style.css,game.js} $O/stage/assets/www/; cp -rL ../monde/assets $O/stage/assets/www/assets
# APERCU=1 : prend la version corrigée non recuite (x_) des lots dont la cuisson finale n'est pas passée
[ -z "${APERCU:-}" ] || for f in $O/stage/assets/www/assets/pack/x_*; do [ -e "$f" ] && mv "$f" "$(dirname $f)/$(basename $f | sed s/^x_//)"; done
find $O/stage \( -name '*.txt' -o -name '*.wav' -o -name '*.map' -o -name '*.py' -o -path '*/pack/essai*' -o -path '*/pack/x_*' \) -delete
$B/aapt2 compile --dir res -o $O/res.zip
$B/aapt2 link -o $O/base.apk -I $P --manifest AndroidManifest.xml --java $O/gen -A $O/stage/assets -0 ogg -0 webp -0 woff2 -0 jpg $O/res.zip
javac -nowarn --release 8 -cp $P -d $O/obj $(find src $O/gen -name '*.java') 2>&1 | grep -v "warning\|JAVA_TOOL\|^Note" || true
$B/d8 --release --min-api 24 --lib $P --output $O/dex $(find $O/obj -name '*.class') 2>&1 | grep -v JAVA_TOOL || true
(cd $O/dex && zip -q ../base.apk classes.dex); $B/zipalign -f -p 4 $O/base.apk $O/aligned.apk
[ -f cle.jks ] || { head -c 24 /dev/urandom | base64 | tr -d '/+=' > cle.pass; keytool -genkeypair -keystore cle.jks -storepass:file cle.pass -keypass:file cle.pass -alias jeu -keyalg RSA -keysize 3072 -validity 10950 -dname "CN=Super Essence Studio" 2>/dev/null; }
$B/apksigner sign --ks cle.jks --ks-pass file:cle.pass --ks-key-alias jeu --out $O/PersonneNeSait-2.0.1.apk $O/aligned.apk 2>&1 | grep -v JAVA_TOOL || true
$B/apksigner verify --verbose $O/PersonneNeSait-2.0.1.apk 2>&1 | grep -E "Verifies|v[123] scheme|ERROR"; ls -la $O/PersonneNeSait-2.0.1.apk
