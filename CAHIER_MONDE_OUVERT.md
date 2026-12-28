# PERSONNE NE SAIT 2.0 : MONDE OUVERT. Cahier des charges

Retour du joueur sur la 1.0 : « les mouvements ne sont pas fous, c'est trop guidé, je voulais un open world ».
Donc : plus de niveaux, plus de vue de haut, plus de suite imposée. UNE carte continue, caméra libre à la troisième personne, un corps agréable à piloter même sans rien faire.

## 1. Promesse
Tu es Ilan, 417, le plus fort du monde, enfermé à La Pupille. Personne ne le sait. **Tu peux sortir quand tu veux.** La question n'est jamais « comment s'évader » mais « qu'est-ce que je fais de ma nuit, et est-ce que je serai dans mon lit à l'appel ».

## 2. Règles de liberté (non négociables)
- Dès la 2e minute de jeu, tout est accessible : toits, mur, forêt, sommet, lac, village, tour. Aucun mur invisible (bord de carte : falaises et brume qui te repose).
- Tous les dons sont disponibles dès le début au niveau 1. Les éclats trouvés dans le monde les renforcent.
- Le final (la Tour de l'Œil) est tentable à tout moment. Couper des relais dans la vallée le rend plus facile, dans n'importe quel ordre, ou pas du tout.
- Pas de flèche au sol. Un compas discret, une carte, des repères que le joueur pose lui-même. Aide désactivable.
- Pas d'échec bloquant : pris = réveil au mitard, d'où on ressort comme on veut.

## 3. Déplacements (priorité n°1)
Référence de ressenti : Infamous, Prototype, Breath of the Wild. Mesures cibles :
- marche 1,7 m/s, course 6, sprint 11, sprint surhumain 24 (après 1,2 s de sprint, traînée, champ de vision qui s'ouvre) ;
- départ perceptible en < 80 ms, arrêt en 0,18 s, demi-tour marqué, corps penché dans les virages ;
- saut normal 1,6 m, tolérance de bord 0,12 s, saut mémorisé 0,15 s ; saut chargé jusqu'à 26 m de haut ;
- escalade de toute paroi, rattrapage de rebord, course au mur, planer (chute freinée), piqué, impact au sol qui propulse les gens ;
- roulade, glissade, nage, jeep ;
- pieds posés sur la pente (IK), regard de la tête, mélange marche/course par vitesse réelle, aucune glissade de pied visible.
- caméra : doigt droit libre, recentrage doux, collision, recul selon la vitesse, jamais dans un mur.

## 4. La carte (1024 x 1024 m, x est, z sud, y haut, mètres)
Origine = pied de la Tour de l'Œil. Plateau de la prison plat, y = 0, rayon 135 m. Niveau du lac y = -24.
| Lieu | Centre (x,z) | Contenu |
|---|---|---|
| **La Pupille** | 0,0 r 112 | mur d'enceinte rond 9 m, 8 miradors, tour 48 m, bloc cellulaire, réfectoire, cour, ateliers, infirmerie-labo, administration, mitard |
| **Le lac noir** | -260,-120 | eau, îlot du labo englouti (-300,-150), barque, ponton |
| **Le barrage** | -330,170 | voûte de béton 30 m, salle des turbines, crête praticable |
| **La forêt des Sourds** | 270,150 | sapins denses, cabane de Soline, clairière aux pierres levées |
| **La carrière** | 290,-190 | gradins, grue, wagonnets, galerie |
| **Le hameau des gardiens** | 60,330 | 9 maisons, place, chapelle, épicerie, garages |
| **Le pont** | -160,420 | pont suspendu, poste-frontière : la sortie de la vallée |
| **L'antenne** | 40,-400 | sommet y≈150, pylône de 40 m, refuge, neige |
Un RELAIS (pylône à lentille orange de 7 m) dans : barrage, carrière, forêt, hameau, antenne. Route : porte sud de la prison (0,112) → hameau → pont, branches vers barrage et carrière.
Bords : montagnes jusqu'à y≈190.

## 5. Systèmes
- **Horloge** : 24 h = 24 min. 7h appel, 8h réfectoire, 9h travail, 12h réfectoire, 13h30 cour, 17h libre, 19h réfectoire, 20h30 appel, 21h30 extinction. Personne ne te force ; ton absence aux DEUX appels est remarquée.
- **Capuche** : visage caché. Capuche mise, on cherche « le Fantôme » (niveau d'alerte 0 à 5). Sans capuche, un don vu, c'est du **soupçon** sur le 417 (0 à 100). À 100 : mitard et fouille.
- **Alerte 0-5** : bâtons, tasers, lourds, drones, traqueurs, hélicoptère. On sème en sortant du cercle de recherche et de vue.
- **Dons** : Bond, Course, Main invisible, Onde de choc, Oubli, Écho. 3 niveaux.
- **Monde vivant** : détenus et gardiens suivent l'horaire ; incidents spontanés (bagarre, convoi, tabassage, évadé, colis, tempête) ; chacun réagit à ce qu'il voit.
- **À faire, sans ordre** : 5 relais, 60 éclats, 12 requêtes, 8 courses de toits, bras de fer, tractions, atelier, combats de la Fosse, 10 carnets d'Aurèle (histoire), 3 traqueurs légendaires, repaires à débloquer, tenues.
- **Fins** : partir seul par le pont ; faire tomber l'Œil et ouvrir les portes ; rester et devenir la légende.

## 6. Image
Heure réelle : aube, jour, crépuscule orangé, nuit pétrole, étoiles, pluie, brouillard, neige en altitude. Ombres du soleil et de la lune, lampes précalculées, herbe et arbres au vent, eau. Palette et polices inchangées. Stylisé peint, formes rondes, rien de cubique.

## 7. Technique
three.js, WebView, hors ligne. ≤ 350 000 triangles et ≤ 160 appels affichés, 60 i/s visés, qualité automatique. APK ≤ 120 Mo.

---
# FORMATS COMMUNS (contrat entre les agents et le moteur)
Repère fichier = three.js : x est, y haut, z sud. Mètres. (Dans Blender : X=x, Y=-z, Z=y. Les fonctions `geo.P`/`props.py` travaillent en repère Blender ; convertir à l'export.) Yaw en degrés, sens three.js (`rotation.y`) ; yaw 0 regarde +z.

Chaque lot `<lot>` produit `monde/assets/pack/<lot>.json`, `<lot>.bin`, `<lot>_lm.webp`.
```
{ "lots": {
   "ext":  {n,v,i,ni,stride:28,chunks},   // structures vues de dehors (murs, toits, sols) : lightmap
   "int":  {...},                          // structures intérieures, masquées au loin   : lightmap
   "gros": {...},                          // gros décors, visibles à 500 m : lumière par sommet
   "petit":{...} },                        // petits décors, masqués à 70 m : lumière par sommet
  "col": { "box":[[cx,cz,hx,hz,y0,y1,yaw,flags],...],      // hx = demi-taille sur x local
           "cyl":[[cx,cz,r,y0,y1,flags],...],
           "ramp":[[cx,cz,hx,hz,y0,y1,yaw,flags],...] },    // monte de y0 à y1 vers +z local, plein dessous
  "zones":[{id,nom,x0,z0,x1,z1,y0,y1,int:0|1,amb:"a_cells"}],
  "lamp":[[x,y,z,force,"#hex",allume]],     // allume 0 toujours, 1 la nuit seulement
  "ent":[{k,id,x,y,z,yaw,...}] }
```
`v`,`i` = décalages dans le .bin (alignés 4) ; indices uint32 ; `chunks` = [[premierIndice,nbIndices,cx,cy,cz,rayon],...], découpage en cellules d'environ 32 m (pack) triées.
Sommet 28 octets : position float32x3 · normale int8x3 normalisée + couche uint8 · couleur uint8x4 (racine carrée du linéaire, a = émission) · uv int16x2 (uv*256, en mètres*0,5) · ext : lightmap uv uint16x2 normalisé (ext/int) OU uint8x4 (gros/petit) = lampes rgb encodées sqrt(L/4) + visibilité du ciel.
Lightmap RGBA : rgb = lumière des lampes seules (soleil et ciel ÉTEINTS), encodée sqrt(L/4) ; a = visibilité du ciel 0..1 (occlusion ambiante). 2048 max par lot. v de lightmap : origine en haut (convention image).
Couches de matière (`layer`) : 0 béton 1 carrelage 2 damier 3 faïence 4 peinture écaillée 5 métal 6 tôle 7 brique 8 tissu 9 bois · 10 herbe 11 roche 12 terre 13 écorce 14 tuile 15 planches 16 neige 17 gravier/route.
flags collision : 1 = laisse voir au travers (grille, rambarde) ; 2 = la caméra l'ignore (petit objet) ; 4 = impossible à escalader.
Les sols praticables sont des `box` (dessus = sol). Marche franchissable seule : 0,45 m. Couloirs ≥ 2,4 m, portes ≥ 1,5 m x 2,5 m, plafonds ≥ 3,4 m (la caméra est derrière le joueur).
```
```
