# Personne ne sait

Tu es le matricule 417, enfermé à La Pupille, une prison perdue au fond d'une vallée. Tu es l'homme le plus fort du monde, et personne ne le sait. Jeu Android en monde ouvert, hors ligne, en français.

![417](publication/2.0/417.jpg)

| La cour | Le hameau | La jeep |
|---|---|---|
| ![](publication/2.0/cour.jpg) | ![](publication/2.0/hameau.jpg) | ![](publication/2.0/jeep.jpg) |

**[Télécharger l'APK 2.0.1](https://github.com/julienots/personne-ne-sait/raw/main/apk/PersonneNeSait-2.0.1.apk)** (79 Mo, Android 7 ou plus récent)

## Le jeu

- La prison et toute la vallée sont ouvertes dès le départ : 5 relais à détruire, 8 courses, des services, des carnets, 3 fins.
- Sans capuche, tu es un détenu et chaque chose anormale fait monter les soupçons. Avec la capuche, tu es le Fantôme et on te traque.
- Six dons à renforcer, une journée de 24 minutes, des détenus et des gardiens qui ont leurs horaires.

## Organisation

- `monde/` : le jeu 2.0 (three.js, esbuild)
- `game/` : la version 1, et les personnages et sons que la 2.0 réutilise
- `tools/` : générateurs Blender/Python (personnages, décors, lumières, sons)
- `android/` : application Android, construite sans Gradle
- `CAHIER_MONDE_OUVERT.md` : cahier des charges de la 2.0

## Construire

```sh
cd monde && npm install && ./build.sh   # jeu dans monde/www
cd ../android && ./build.sh             # APK dans android/out (SDK Android 35 dans /opt/android)
```

La clé de signature n'est pas dans le dépôt. Sans elle, le script en crée une nouvelle, et l'APK obtenu ne peut pas mettre à jour une version déjà installée.

## Crédits

Super Essence Studio. Animations : Universal Animation Library 1 et 2, Quaternius (CC0). Matières : PolyHaven (CC0). Voix : synthèse Piper, corpus SIWIS, Hi-Fi TTS et MLS (CC BY 4.0), retravaillées. Moteur : three.js (MIT). Le détail est dans l'écran Crédits du jeu.
