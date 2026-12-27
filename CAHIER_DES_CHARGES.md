# PERSONNE NE SAIT : cahier des charges

Super Essence Studio. Jeu 3D mobile Android, paysage, hors ligne, français, sans achat ni pub.

## 1. Pitch
Tu es Ilan, matricule 417, le détenu le plus fort du monde. Toute la prison te prend pour un faible, et c'est ta seule protection. **La règle du jeu : utilise tes pouvoirs, mais ne laisse jamais personne en témoigner.**

La directrice Carrel a construit l'Iris, un panoptique enterré, pour attraper une seule personne. Elle sait qu'elle est dedans. Elle ne sait pas laquelle des 312.

## 2. Boucle
- 30 s : observer un cône de vision, choisir un pouvoir, agir hors des regards. Si on t'a vu : 6 s pour effacer le souvenir du témoin avant l'appel radio.
- 5 min : une nuit = une infiltration avec objectif, 3 éclats cachés, 3 défis.
- 1 partie : 10 nuits, 10 journées dans la rotonde (bras de fer, tractions, atelier, requêtes, boutique), 3 fins. Visé : 3 à 4 h.

## 3. Ce qui le rend différent
Le pouvoir est un risque. Le jeu ne demande pas « es-tu assez fort ? » mais « as-tu été vu ? ». Le jour, il faut *mal* jouer exprès : gagner sans écraser, s'arrêter à la traction qu'un humain peut faire.

## 4. Direction artistique
- Forme dominante : le CERCLE et l'arc (panoptique, hublots, voûtes, tables rondes). Interdit : la boîte brute, l'angle vif non chanfreiné.
- 5 couleurs : nuit pétrole #0D2326, sodium #F08A3C, papier #F4E8D0, don #58F5C6, alarme #E23D3D.
- Tenue des détenus : ocre orangé #C8672E ; Ilan : bas de combinaison ocre noué à la taille, débardeur crème. Gardiens : bleu pétrole sombre + gilet, brassard crème. Traqueurs : manteau anthracite, visière ambre.
- Style : figurines stylisées, tête un peu grande, grandes mains, matières peintes, éclairage précalculé (Cycles) à contraste chaud/froid.
- Symbole : l'œil fermé (iris barré d'une paupière).
- Polices : « Bricolage Grotesque » (titres, extra-gras, étroit) + « Atkinson Hyperlegible » (texte).

## 5. Pouvoirs (« dons »)
| id | Nom | Effet | Débloqué | Visible ? |
|---|---|---|---|---|
| frappe | Frappe | Assomme net, brise murs fissurés, portes, caisses. Bruyant | N1 | oui |
| oubli | Oubli | Efface la mémoire d'un témoin ou d'un gardien en alerte (portée 9 m) | N1 | non |
| main | Main invisible | Saisit et lance objets/corps à distance | N2 | oui |
| ombre | Pas d'ombre | Bond de 5 m, traverse barreaux et lasers | N3 | oui |
| souffle | Souffle retenu | Ralentit le temps 4 s | N4 | non |
| echo | Écho | Voit à travers les murs, révèle les passages cachés | N6 | non |
3 niveaux chacun, payés en éclats. Jauge « Retenue » (énergie) régénérée.

## 6. Témoins et soupçon
- Voir un don = TÉMOIN (gardien, caméra, savant). Compte à rebours 6 s. Oubli, assommer ou casser la caméra annule. Sinon : +soupçon et alarme.
- Soupçon 0-100 conservé entre les nuits. Baisse le jour en jouant les faibles. À 100 : fouille (perte de tickets, retour à 60). Jamais de blocage.
- La Liste : 312 → 1 suspect, ton rang affiché chaque matin.

## 7. Ennemis
Gardien, Gardien lourd (bouclier, insensible de face), Caméra, Drone rond, Traqueur (diapason : sent un don utilisé à moins de 9 m), Savant (fuit vers l'alarme), rayon de l'Iris. Boss : Brack, Voss, l'Œil.

## 8. Nuits
1 Extinction des feux (aile des cellules) · 2 Linge sale (buanderie) · 3 Chambre froide (cuisines) · 4 Sous pression (chaufferie) · 5 La Fosse (boss Brack : foule autour, dons seulement quand la lumière saute) · 6 Salle blanche (laboratoire) · 7 Papier carbone (archives, traqueurs) · 8 Le diapason (boss Voss) · 9 L'émeute (combat libre) · 10 La Pupille (tour, boss, choix final).

## 9. Jour : la rotonde
PNJ : Basile (bibliothécaire, lore), Nour (électricienne, boutique), Milo (gamin, requêtes), Gros-Louis (bras de fer), Brack (patrouille). Mini-jeux : bras de fer (rester dans la zone « crédible »), tractions (rythme, s'arrêter à temps), atelier (circuits à relier). 8 requêtes secondaires.

## 10. Audio
Musique originale en couches (calme, soupçon, alerte), thèmes jour, boss, fin. Ambiances par lieu. Pas selon le sol. Voix françaises pour toutes les scènes, sous-titres toujours affichés.

## 11. Technique
Three.js + WebView natif, tout hors ligne. minSdk 24, targetSdk 35. 60 i/s visés, qualité auto (résolution, ombres, post-traitement). Personnages ≤ 8 000 triangles, niveau ≤ 90 000, ≤ 120 appels de dessin. Sauvegarde versionnée + copie de secours. Pause sur appel/veille. Bouton retour géré.

## 12. Critères de livraison
Grille qualite-jeu-mobile complète, partie jouée de bout en bout par un bot, zéro erreur console, captures relues une par une sur 4 formats.
