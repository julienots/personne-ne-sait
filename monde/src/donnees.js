// Données de jeu : dons, objets à acheter, requêtes, lieux
export const DON={
 bond:{n:'Bond',c:'#58F5C6',d:['Maintiens Saut et relâche : 20 m de haut.','30 m, charge plus vite.','42 m. La vallée devient petite.']},
 course:{n:'Course',c:'#58F5C6',d:['Cours sans t\'arrêter : 20 m/s, même sur les murs.','24 m/s.','29 m/s. Plus vite que leurs jeeps.']},
 main:{n:'Main invisible',c:'#58F5C6',d:['Attrape une caisse, un baril ou un homme, puis lance.','Attrape les jeeps et les boucliers. Plus loin, plus fort.','Même une jeep qui roule. 42 m/s.']},
 onde:{n:'Onde de choc',c:'#58F5C6',d:['Repousse tout devant toi. En chute, Frappe écrase le sol.','Plus large, plus violente.','15 m. Les portes ne discutent plus.']},
 oubli:{n:'Oubli',c:'#58F5C6',d:['Ceux qui t\'ont vu à moins de 11 m oublient.','16 m, et l\'alerte retombe.','24 m. Même les traqueurs.']},
 echo:{n:'Écho',c:'#58F5C6',d:['Les murs deviennent du verre pendant 7 s.','75 m, 10 s, les éclats résonnent.','130 m, 14 s.']}};
export const DK=['bond','course','main','onde','oubli','echo'],PRIX=[0,3,6];
export const BOUTIQUE={ration:{n:'Double ration',d:'+25 de santé. Nour ne dit pas d\'où ça vient.',p:8},gants:{n:'Gants lestés',d:'Tes coups font un quart de plus.',p:12},radio:{n:'Radio de gardien',d:'Leur zone de recherche et leurs positions s\'affichent sur ta carte.',p:14},carte:{n:'Carte annotée',d:'Les éclats à moins de 150 m apparaissent sur ta carte.',p:16},uniforme:{n:'Uniforme de gardien',d:'Sans capuche et sans don, on te laisse passer presque partout. À enfiler sur un lit.',p:20},badge:{n:'Badge copié',d:'Les portes à badge s\'ouvrent devant toi.',p:10}};
export const REQ={
 photos:{n:'Les photos de Milo',q:'milo',l:'Dans un casier de la buanderie.',r:6},
 colis:{n:'Le colis',q:'milo',l:'À l\'épicerie du hameau.',r:8,ap:'photos'},
 fosse:{n:'La Fosse',q:'louis',l:'Gagne trois combats sous les ateliers.',r:12},
 jeep:{n:'Au fond du lac',q:'louis',l:'Une jeep, de l\'eau. Débrouille-toi.',r:10,ap:'fosse'},
 revanche:{n:'La revanche',q:'louis',l:'Un vrai bras de fer. Personne ne regarde.',r:5,ap:'jeep'},
 cameras:{n:'Six lentilles',q:'nour',l:'Casse six caméras.',r:10},
 bobines:{n:'Deux bobines',q:'nour',l:'Une au barrage, une à la carrière.',r:12,ap:'cameras'},
 fleurs:{n:'La neuvième pierre',q:'basile',l:'Le cercle de pierres, dans la forêt.',r:6},
 dossier:{n:'Le dossier d\'Émeri',q:'emeri',l:'Dans le bureau de Carrel.',r:12},
 truque:{n:'Combat truqué',q:'brack',l:'À la Fosse, couche-toi au bout d\'une minute.',r:14,ap:'fosse'},
 cerf:{n:'Le cerf-volant',q:'garde',l:'En haut du pylône de l\'antenne.',r:8},
 boite:{n:'La boîte à musique',q:'soline',l:'Dans la cabane de la forêt.',r:6}};
export const LIEUX=[['La Pupille',0,0,112],['Le lac noir',-260,-120,110],['Le labo englouti',-300,-150,32],['Le barrage',-330,170,80],['La forêt des Sourds',270,150,95],['La carrière',290,-190,85],['Le hameau',60,330,75],['Le pont',-160,420,60],['L\'antenne',40,-400,60],['Le ponton',-190,38,26]];
export const RELAIS={barrage:'du barrage',carriere:'de la carrière',foret:'de la forêt',hameau:'du hameau',antenne:'de l\'antenne'};
export const LORE=['Trois cent douze détenus. Un seul les intéresse.','Ils n\'ont pas construit cette prison pour te punir. Ils l\'ont construite pour te trouver.','Onze jours que tu perds au bras de fer. Exprès.','L\'Œil voit tous les dons. Il ne supporte pas de se voir.','L\'appel est à sept heures. D\'ici là, la vallée est à toi.','Au hameau, on raconte qu\'un homme court plus vite que les jeeps.','Aurèle a tenu la digue avec son dos. Tout le village l\'a vu. C\'était ça, l\'erreur.','Neuf pierres dans la forêt. Tais-toi assez longtemps et tu entendras les autres.'];
export const FINS={partir:'Parti',portes:'Les portes ouvertes',legende:'La légende'};
export const DIFF={facile:{n:'Tranquille',dmg:.55},normal:{n:'Normal',dmg:1},dur:{n:'Surveillé',dmg:1.5}};
export const TUTO={cam:['Regarde autour de toi','Glisse à droite de l\'écran pour tourner la caméra.'],bond:['Saut','Appuie : saut. Maintiens au sol : tu charges un bond de vingt mètres. Maintiens en l\'air : tu planes.'],grimpe:['Tu grimpes à tout','Pousse contre un mur. Avec Course, tu le montes en courant.'],capuche:['La capuche','Capuche mise, on cherche le Fantôme, pas toi. Tu frappes aussi bien plus fort.'],oubli:['On t\'a vu','Il appelle le central. Oubli efface ce qu\'il a vu.'],parfait:['Esquive parfaite','Esquive au dernier moment : le temps s\'étire et l\'énergie revient.'],main:['Main invisible','Touche pour attraper ce que tu regardes, retouche pour lancer.'],impact:['En l\'air','Frappe en plein saut : tu tombes comme une pierre.'],plane:['Planer','Course en planant pour piquer. Relâche pour remonter.'],eclat:['Un éclat','Un reste d\'Essence. Trois éclats renforcent un don, dans le menu.']};
