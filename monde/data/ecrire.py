import json
D={}
def s(id,*l): D[id]=[list(x.split(' : ',1)) for x in l]
s('intro','ilan : Ils ont construit cette prison pour une seule personne.','ilan : Trois cent douze détenus. Un seul qui les intéresse.','ilan : Leur problème, c\'est qu\'ils ne savent pas lequel.','ilan : Moi, si.')
s('lit','basile : Tu dors pas, petit. Je t\'entends pas dormir.','basile : Ces barreaux, tu pourrais les tordre comme des spaghettis. On le sait tous les deux.','ilan : Je vois pas de quoi vous parlez.','basile : Bien sûr. L\'appel est à sept heures. D\'ici là, la nuit est à toi. Fais-en ce que tu veux.')
s('dehors','ilan : La vallée. Le lac, la forêt, le village. Et personne pour me dire où aller.')
s('capuche','ilan : Capuche mise, je ne suis plus le 417. Je suis juste un problème de plus pour eux.')
s('soline_loin','soline : Ilan ? Je t\'entends. Je sais pas comment, mais je t\'entends.','ilan : Où es-tu ?','soline : Sous la tour. Ils m\'ont branchée à leur Œil. Cinq relais, dans la vallée. C\'est eux qui le nourrissent.','soline : Fais ce que tu veux. Mais reste pas trop longtemps sans venir, d\'accord ?')
R=dict(barrage=['nour : Le barrage vient de lâcher un relais. La moitié de mes ampoules ont dit merci.','carrel : Un relais en moins. Il est sorti de ma prison, et il y est revenu. Il y est revenu.'],
 carriere=['carrel : La carrière ne répond plus. Trouvez-moi qui. Trouvez-moi comment.','voss : Il a frappé la pierre. Elle vibre encore. Jolie note.'],
 foret=['soline : J\'ai senti le relais de la forêt tomber. J\'ai moins froid. Merci.','ilan : Encore un peu, Soline.'],
 hameau=['garde : Central, ici le hameau. Le relais est par terre. Non, pas en panne. Par terre.','carrel : Ils dorment à côté, et ils n\'ont rien vu. Je paie des aveugles.'],
 antenne=['ilan : D\'ici, la prison tient dans ma main.','voss : Au sommet, sans corde, en pleine nuit. Directrice, vous ne cherchez pas un homme. Vous cherchez le vent.'])
for k,v in R.items(): s('relais_'+k,*v)
s('relais_tous','soline : Les cinq. Ilan, il est presque aveugle. C\'est maintenant, si tu veux.','ilan : Je monte.')
C=['Je m\'appelle Aurèle. J\'écris ceci pour mon frère, qui range les livres et qui finira par trouver.','La directrice est polie. Elle me demande de soulever des choses. Hier, une cuillère. Aujourd\'hui, un camion.','J\'ai tenu la digue avec mon dos, la nuit de la crue. Le village entier m\'a vu. C\'est là que tout a commencé.','Ils ne me craignent pas. C\'est pire. Ils prennent des notes.','Il y a neuf pierres dans la forêt. Quand on se tait assez longtemps au milieu, on entend ceux qui sont comme nous.','Elle veut un œil qui ne cligne jamais. Je lui ai dit que ça rendait fou. Elle a noté ça aussi.','Aujourd\'hui, j\'ai sauté du pylône, juste pour voir. Le ciel m\'a gardé longtemps. Je conseille.','Si tu es fort, on te demandera d\'être utile. Sois libre d\'abord.','Ils ont dessiné la prison en rond. Je sais ce qu\'ils mettront au milieu. Ce sera moi.','Basile, si tu lis ça : je n\'ai pas eu mal. Range-moi à la lettre A.']
for i,t in enumerate(C): s(f'carnet_{i}','basile : '+t)
s('carnets_fin','ilan : J\'ai retrouvé les dix carnets.','basile : A comme Aurèle. Je lui avais gardé la place.','basile : Il aurait aimé te voir voler, petit.')
# requêtes : _d = demande, _f = fin
s('photos_d','milo : Brack m\'a pris mes photos. Celles de ma mère. Il les garde à la buanderie, dans un casier.','milo : Je te demande rien, hein. Je te raconte, c\'est tout.')
s('photos_f','milo : C\'est elle, là, avec le chien. Comment t\'as fait ? Non. Dis rien.')
s('colis_d','milo : Ma mère m\'envoie un colis chaque mois. Il s\'arrête à l\'épicerie du hameau, et il va jamais plus loin.','milo : C\'est à trois cents mètres et c\'est le bout du monde.')
s('colis_f','milo : Des sablés ! Attends. Attends, le hameau, c\'est dehors. T\'es sorti ?','ilan : Mange tes sablés.')
s('fosse_d','louis : Sous les ateliers, il y a la Fosse. Trois combats, tu gagnes, on te respecte. Tu perds, on rigole.','louis : Mais gagne pas trop vite. Ça ferait louche.')
s('fosse_f','louis : Trois sur trois. T\'as fait durer le dernier exprès, avoue.','ilan : Il était costaud.','louis : Il faisait soixante kilos.')
s('jeep_d','louis : Tu sais ce qui me ferait plaisir ? La jeep de Brack. Au fond du lac.','louis : C\'est une image, hein. Évidemment que c\'est une image.')
s('jeep_f','louis : Il paraît que la jeep du chef a appris à nager.','ilan : Il paraît.','louis : Mon anniversaire, c\'est en mars. Je dis ça.')
s('cameras_d','nour : Leurs caméras ont des lentilles japonaises. Très jolies. Très chères. Six, ça me suffirait.')
s('cameras_f','nour : Six lentilles, et pas une rayure. Toi, tu casses avec délicatesse.')
s('bobines_d','nour : Il me faut deux bobines de cuivre. Une au barrage, une à la carrière. Je peux pas franchement y aller à pied.','nour : Si quelqu\'un pouvait, bien sûr. Je parle dans le vide.')
s('bobines_f','nour : Quarante kilos pièce. Tu les as portées sous le bras ?','ilan : J\'ai roulé la deuxième.')
s('fleurs_d','basile : Mon frère a une pierre à son nom, dans la forêt. Neuf pierres en cercle, tu verras.','basile : Je n\'y suis jamais allé. Tu poserais quelque chose pour moi ? Des fleurs, ça ira.')
s('fleurs_f','ilan : C\'est fait. Il y avait du soleil.','basile : Il a toujours eu de la chance avec le temps.')
s('dossier_d','emeri : Je n\'ai pas dormi depuis trois ans. Il y a un dossier dans le bureau de Carrel. Mon nom est dessus.','emeri : Sans ce dossier, elle ne me tient plus. Et sans moi, son Œil n\'a plus de médecin.')
s('dossier_f','emeri : Vous l\'avez. Vous l\'avez vraiment. Je vais augmenter le chauffage, pour votre sœur. C\'est un début.')
s('truque_d','brack : Toi, le Mou. Vendredi, à la Fosse, j\'ai misé gros. Sur l\'autre.','brack : Tu te couches au bout d\'une minute. Pas avant, pas après. Compris ?')
s('truque_f','brack : Une minute pile. T\'es né pour perdre, toi.','ilan : Merci, chef.')
s('cerf_d','garde : Hé, toi, avec la capuche. Me fais pas de mal, je suis pas en service.','garde : C\'est ma fille. Son cerf-volant est accroché en haut du pylône de l\'antenne. Elle pleure depuis hier.','garde : Il paraît que tu voles.')
s('cerf_f','garde : Elle va même pas me croire. Écoute, moi, la nuit, je regarde souvent mes chaussures. Voilà.')
s('boite_d','soline : Ma boîte à musique est restée dans la cabane, dans la forêt. Tu te souviens de l\'air ?','ilan : Fa dièse, do dièse.','soline : J\'aimerais bien l\'avoir, ici.')
s('boite_f','soline : Je l\'entends à travers la vitre. T\'as même remonté le ressort.')
s('revanche_d','louis : Dis-moi un truc. Depuis tout ce temps, tu perds exprès ?','ilan : Non.','louis : D\'accord. Alors on en refait un. Un vrai. Personne regarde.')
s('revanche_f','louis : Voilà. Merci. Maintenant je sais, et je sais rien.')
# premières rencontres
s('r_basile','basile : Assieds-toi, petit. Trente ans que je range les livres ici, j\'en ai vu passer, des costauds.','basile : Les vrais costauds, on ne les remarque jamais. Tu me suis ?','ilan : Non.','basile : Bonne réponse.')
s('r_nour','nour : Salut le Mou. Moi c\'est Nour. Je répare les fusibles, je répare les problèmes.','nour : Tu m\'apportes des tickets, je te trouve du matériel. Pas de questions, pas de crédit.')
s('r_milo','milo : Eh, t\'es nouveau toi aussi ? Moi c\'est Milo. Reste à côté de moi à la cantine, à deux on a l\'air plus nombreux.')
s('r_louis','louis : Encore toi, le Mou ? T\'aimes ça, perdre ?','louis : Allez, pose ton coude. Et respire, on dirait que tu vas pleurer.')
s('r_soline','soline : Ilan ? T\'es complètement idiot. T\'as fait exprès de te faire arrêter ?','ilan : Je viens te sortir de là.','soline : Pas comme ça. La cuve est reliée à la tour. Si tu l\'ouvres d\'ici, elle me tue.','soline : C\'est l\'Œil qu\'il faut éteindre. Quand tu seras prêt. Pas avant.')
# haut-parleurs du matin
s('m_calme','carrel : Bonjour à tous. Nuit calme. Je n\'aime pas les nuits calmes.')
s('m_fantome','carrel : Bonjour à tous. Un homme cagoulé s\'est promené sur mes toits. Je le félicite. Et je le trouverai.')
s('m_relais','carrel : Bonjour à tous. On m\'a cassé un relais cette nuit. Trois ans de travail. La soupe sera froide.')
s('m_soupcon','carrel : Bonjour à tous. La liste raccourcit, et je dors de mieux en mieux.')
s('m_absent','carrel : Il manquait un homme à l\'appel. Un seul. Qu\'il sache que je compte très bien.')
s('m_voss','voss : Je n\'ai pas besoin de voir. J\'entends. Chaque don fait une note.')
s('m_brack','brack : En rang ! Le premier qui parle passe la journée debout !')
s('pris_1','brack : Alors, on se promène ? Le mitard, ça calme.')
s('pris_2','ilan : Une porte en acier. C\'est gentil, ils ont pensé à moi.')
s('pris_3','carrel : Relâchez-le ce soir. Je veux voir où il va.')
s('evade_i','milo : Hé ! Psst ! J\'ai sauté du camion ! Je sais pas ce qui m\'a pris !','milo : Je veux rentrer. Enfin, non. Enfin, tu m\'accompagnes ?')
s('traq_1','voss : J\'ai envoyé mon meilleur élève écouter la forêt. Il n\'a rien ramené. Pas même lui.')
s('traq_2','voss : Deux élèves perdus. Tu ne te caches plus, tu composes.')
s('traq_3','voss : Trois. Alors c\'est à moi. Je t\'attends où tu voudras, quatre cent dix-sept. Je n\'ai rien dit à la directrice.')
s('voss_combat','voss : Pas de témoins. Pas de caméras. Rien que toi, moi, et la note.','voss : Montre-moi. Une fois. En grand.')
s('voss_fin','voss : Magnifique. Elle ne te mérite pas.','voss : Je suis devenu sourd, je crois. Quel repos.')
s('tour_debut','carrel : Monte, Ilan. Je suis au sommet. Ta sœur aussi.','ilan : Vous connaissez mon nom.','carrel : Depuis ce soir. Il ne restait plus que toi.')
s('tour_boss','carrel : Trois ans, une prison, trois cent douze hommes. Tout ça pour toi. Tu devrais être flatté.','carrel : L\'Œil voit tes dons. Tous. Montre-lui.')
s('tour_mi','soline : Ilan ! Il ne supporte pas de se voir ! Casse ses vitres !')
s('tour_fin','carrel : Et maintenant ? Tu vas faire quoi, Ilan ? Le dire à tout le monde ?')
s('pont','ilan : Le bout du pont. Après, il n\'y a plus de vallée, plus de murs.','ilan : Je peux partir maintenant. Il me suffit de marcher.')
s('fin_partir','ilan : J\'ai marché jusqu\'au matin sans me retourner.','soline : Ilan ? Je t\'entends moins bien. Tu es loin ?','ilan : Personne n\'a jamais su qui manquait. Moi, si.')
s('fin_portes','ilan : Oui. À tout le monde. C\'est vous qui m\'avez donné trois cent onze témoins.','carrel : Ils vont te chasser jusqu\'à la fin de tes jours.','milo : C\'est lui ! C\'est le Mou ! Enfin non, c\'est Ilan !','soline : Bon. Maintenant, tout le monde sait.','ilan : Il était temps.')
s('fin_legende','ilan : Rien. Je vais rester dans le coin.','soline : Dans le coin ? Ici ?','ilan : Quelqu\'un construira une autre prison. Je veux être là quand il posera la première pierre.','basile : Matricule 417. Introuvable. Et pourtant, certains soirs, on entend courir sur les toits.')
G=['a','b','c']
B={'suspect':["C'était quoi, ça ?","Y a quelqu'un ?","J'ai entendu un truc.","Montre-toi !"],
'alerte':['Détenu dehors !','Toi ! Bouge plus !','Je le vois !','Le Fantôme ! Il est là !'],
'evade':["Un détenu, ici ? Mais comment il est sorti ?","Le 417 ! Il est dehors !"],
'perdu':['Il a filé.',"Je l'ai perdu.",'Il peut pas être loin.','Il a sauté par-dessus le mur. Le mur !'],
'temoin':["Il a... t'as vu ça ?","C'est pas humain !","Central ! C'est lui, c'est lui !"],
'oubli':['Euh... je faisais quoi, moi ?','Tiens. Je suis où, là ?',"J'ai un trou, d'un coup."],
'repos':['Encore quatre heures. Quatre.','Il fait un froid, cette nuit.',"Ma femme m'a encore laissé des lentilles.",'On garde quoi, au juste ? Personne me le dit.','Tu crois au Fantôme, toi ?'],
'rentre':["Qu'est-ce que tu fais là, toi ? Rentre en cellule.","C'est interdit, ici. Dégage."],
'renfort':['Envoyez les renforts !','Il nous faut les lourds !',"L'hélico, vite !"]}
J={'scenes':D,'barks':{k:{g:v for g in G} for k,v in B.items()}}
J['barks']['detenu']={'louis':['Salut le Mou.','Bouge, le Mou, tu fais de l\'ombre.','T\'as une sale mine.'],'milo':['T\'as entendu, cette nuit ? Sur les toits ?','Moi je crois que c\'est un oiseau. Un gros.','Il paraît qu\'il soulève des camions.']}
J['barks']['detenu_fan']={'louis':['Vas-y, le Fantôme !','Mets-leur la misère !'],'milo':['C\'est lui ! C\'est le Fantôme !','Oh la vache. Oh la vache !']}
J['barks']['village']={'nour':['Encore cette sirène.','Rentrez les enfants !'],'basile':['Belle journée. Trop calme.','J\'ai vu un homme voler. Et je n\'avais rien bu.']}
json.dump(J,open('dialogues.json','w'),ensure_ascii=False,indent=1)
print(len(D),'scènes',sum(map(len,D.values())),'répliques',sum(len(t) for c in J['barks'].values() for t in c.values()),'cris')
