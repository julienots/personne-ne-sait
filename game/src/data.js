export const ORDER=['n1','n2','n3','n4','n5','n6','n7','n8','n9','n10'];
export const SUSP=[312,248,161,97,52,28,12,5,2,1];           // la Liste, au matin
export const POW={
  frappe:{n:'Frappe',night:1,cost:28,cd:.9,seen:1,c:[1,.62,.3],txt:'Un coup net. Assomme, brise murs fissurés, caisses et caméras.',up:['','Onde de choc : touche tout ce qui est devant toi','Le bouclier et la porte blindée cèdent aussi']},
  oubli:{n:'Oubli',night:1,cost:30,cd:1.2,seen:0,c:[.35,.96,.78],txt:'Efface le souvenir d\'un témoin ou calme un gardien. Personne ne le remarque.',up:['','Portée de 9 à 13 mètres','Touche tout le monde autour de la cible']},
  main:{n:'Main invisible',night:2,cost:18,cd:.4,seen:1,c:[.45,.85,1],txt:'Soulève un objet à distance. Vise, relâche : il part.',up:['','Projectile plus lourd : assomme les gardes lourds','Soulève aussi les gardiens']},
  ombre:{n:'Pas d\'ombre',night:3,cost:24,cd:.7,seen:1,c:[.62,.55,.95],txt:'Bond de cinq mètres. Traverse barreaux, lasers et vapeur.',up:['','Bond de sept mètres','Après un bond, deux secondes sans être vu']},
  souffle:{n:'Souffle retenu',night:4,cost:40,cd:2,seen:0,c:[.96,.9,.7],txt:'Le monde ralentit pendant quatre secondes. Pas toi.',up:['','Dure six secondes','Les gardiens au ralenti ne voient presque plus rien']},
  echo:{n:'Écho',night:6,cost:18,cd:1.5,seen:0,c:[.4,.95,.8],txt:'Une onde révèle les gardiens et les passages derrière les murs.',up:['','Dure dix secondes','Révèle aussi éclats et trajets']},
};
export const PK=Object.keys(POW);
export const UPC=[0,3,5];
export const NIGHTS={
  n1:{t:'Extinction des feux',s:'Aile des cellules',chrono:240,obj:[['Écarte les barreaux de ta cellule','door:c1'],['Trouve un passage : la réserve, puis le mur fissuré','door:fissure'],['Prends le badge dans le poste de contrôle','item:badge'],['Lis le registre des transferts','sw:reg'],['Rejoins la trappe au bout de l\'aile','exit']]},
  n2:{t:'Linge sale',s:'Buanderie',chrono:270,obj:[['Actionne le levier derrière la grille','sw:lev1'],['Vole le badge dans le bureau','item:badge'],['Prends l\'ascenseur de service','exit']]},
  n3:{t:'Chambre froide',s:'Cuisines',chrono:280,obj:[['Traverse les barreaux de la chambre froide','pass:b1'],['Franchis les lasers','pass:l1'],['Fouille le monte-charge','sw:plateau'],['Descends','exit']]},
  n4:{t:'Sous pression',s:'Chaufferie',chrono:330,obj:[['Ferme les trois vannes','sw:v1|v2|v3'],['Rejoins l\'ascenseur','exit']]},
  n5:{t:'La Fosse',s:'Face au chef Brack',chrono:200,boss:1,obj:[['Encaisse. Frappe avec tes dons seulement dans le noir','boss']]},
  n6:{t:'Salle blanche',s:'Laboratoire',chrono:340,obj:[['Trouve les deux terminaux cachés','sw:s1|s2'],['Entre dans la salle de la cuve','sw:soline']]},
  n7:{t:'Papier carbone',s:'Archives',chrono:360,obj:[['Réunis les trois dossiers','item:doc1|doc2|doc3'],['Sors par le bureau des transferts','exit']]},
  n8:{t:'Le diapason',s:'Face à Voss',chrono:220,boss:1,obj:[['Rends Voss sourd : attire-le près des haut-parleurs, puis brise-les','boss']]},
  n9:{t:'L\'émeute',s:'Tous les blocs',chrono:300,obj:[['Repousse la première ligne','wave:1'],['Tiens le pont de la rotonde','wave:2'],['Libère le couloir de Milo','wave:3'],['Enfonce la porte de Milo','door:milo'],['Rejoins Milo','sw:milo']]},
  n10:{t:'La Pupille',s:'Sommet de la tour',chrono:420,boss:1,obj:[['Coupe les deux relais','sw:s1|s2'],['Entre dans la salle de l\'Œil','boss'],['Renvoie son regard avec les miroirs','boss']]},
};
export const TUTO={
  start:['Déplace-toi','Pouce gauche, n\'importe où. Pousse à fond pour courir. Courir s\'entend.'],
  bend:['Écarte les barreaux','Personne dans le couloir ? Appuie sur le gros bouton.'],
  mur:['Frappe','Le bouton du poing. Vérifie d\'abord que personne ne regarde.'],
  temoin:['Il t\'a vu','Six secondes avant son appel radio. Vise-le avec Oubli, ou assomme-le.'],
  crouch:['Accroupi','Tu ne fais plus de bruit. Derrière un gardien, le gros bouton l\'endort.'],
  main:['Main invisible','Touche le bouton pour soulever l\'objet le plus proche. Glisse pour viser, relâche pour lancer. Sur un levier, il l\'actionne.'],
  ombre:['Pas d\'ombre','Glisse le bouton vers les barreaux et relâche.'],
  souffle:['Souffle retenu','Le temps ralentit, pas toi. Passe les pales et la vapeur.'],
  echo:['Écho','Certains murs sonnent creux. Écoute, puis frappe.'],
  traqueur:['Traqueurs','Ils sentent tout don utilisé dans leur cercle. Sers-toi de tes mains et de tes pieds.'],
  brack:['Devant tout le monde','Pas de don en pleine lumière. Esquive, encaisse, et attends que Nour coupe le courant.'],
  voss:['Voss t\'entend','Un don utilisé loin d\'un haut-parleur te trahit. Attire-le contre l\'enceinte, puis brise-la.'],
  oeil:['L\'Œil','Place-toi derrière un miroir quand le rayon arrive. Frappe quand il cligne.'],
  libre:['Plus de caméras','Cette nuit, tout le monde peut regarder.'],
  hide:['Casier','Entre dedans. Un gardien qui ne t\'a pas vu entrer n\'ira pas chercher.'],
};
export const SHOP=[
  {id:'semelles',n:'Semelles de feutre',d:'Tes pas s\'entendent deux fois moins loin.',p:60,day:1},
  {id:'bandages',n:'Bandages de boxe',d:'Tu encaisses un coup de plus.',p:50,day:1},
  {id:'thermos',n:'Thermos de Basile',d:'Ta retenue revient plus vite.',p:80,day:2},
  {id:'carnet',n:'Carnet des rondes',d:'Les éclats proches apparaissent au bord de l\'écran.',p:70,day:3},
  {id:'brouilleur',n:'Brouilleur radio',d:'Les témoins mettent deux secondes de plus à appeler.',p:90,day:4},
  {id:'faux',n:'Certificat médical',d:'Une séance de plus par jour à chaque activité.',p:75,day:5},
];
export const QUESTS=[
  {id:'q_photos',who:'milo',day:2,t:'Les photos de Milo',d:'Retrouve les photos de sa mère, cachées dans la buanderie.',item:'photos',night:'n2',tk:40,ec:1},
  {id:'q_basket',who:'milo',day:3,t:'Une paire de baskets',d:'Récupère ses baskets dans l\'économat des cuisines.',item:'basket',night:'n3',tk:45,ec:0},
  {id:'q_fils',who:'nour',day:1,t:'Fils croisés',d:'Répare deux tableaux à l\'atelier.',stat:'circuits',n:2,tk:35,ec:0},
  {id:'q_perd',who:'louis',day:1,t:'Le Mou',d:'Trois bras de fer crédibles contre Gros-Louis.',stat:'bras',n:3,tk:30,ec:0},
  {id:'q_fant',who:'basile',day:2,t:'Une nuit sans histoire',d:'Termine une nuit sans laisser un seul témoin parler.',stat:'propres',n:1,tk:20,ec:1},
  {id:'q_trac',who:'louis',day:3,t:'Travailler le dos',d:'Trois séances de tractions crédibles.',stat:'tractions',n:3,tk:35,ec:0},
  {id:'q_cam',who:'nour',day:4,t:'Pièces détachées',d:'Casse six caméras.',stat:'cameras',n:6,tk:60,ec:0},
  {id:'q_oub',who:'basile',day:5,t:'Trous de mémoire',d:'Efface dix souvenirs.',stat:'oublis',n:10,tk:40,ec:1},
];
export const DIFF={histoire:{n:'Histoire',see:.62,dmg:.6,wit:1.4,sus:.6},normal:{n:'Normal',see:1,dmg:1,wit:1,sus:1},dur:{n:'Personne ne sait',see:1.35,dmg:1.45,wit:.75,sus:1.5}};
export const LORE=['Ils ont construit cette prison pour une seule personne.','Trois cent douze détenus. Un seul qui les intéresse.','Les vrais costauds, on ne les remarque jamais.','La prison est ronde pour que chacun se sente vu.','Le chef a glissé. Tout le monde l\'a vu.','Sans sel, sans noix. Niveau moins trois.','Chaque don fait une note.','Ici, on t\'appelle le Mou. C\'est parfait.'];
export const ENDS={oubli:{t:'L\'oubli',d:'Efface la mémoire de toute la prison.',e:'Personne ne sait.'},lumiere:{t:'La lumière',d:'Sors par la grande porte, devant tout le monde.',e:'Maintenant, tout le monde sait.'},gardien:{t:'Le gardien',d:'Reste, et que cette prison soit à toi.',e:'Personne ne sait d\'où il sort.'}};
