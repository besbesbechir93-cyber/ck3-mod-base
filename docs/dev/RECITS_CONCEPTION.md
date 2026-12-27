# Grands récits (0.13.0 à 0.16.0)

Deux récits longs sur le modèle des story cycles du jeu (l'eunuque de l'empereur, le Cid). Le joueur les voit dans la fenêtre du personnage : figures, jauges, explication. L'ordinateur les vit aussi, avec ses propres choix. Code produit par `tools/gen/v12/`. État : contrôles statiques seulement.

## Le calife et sa garde turque

Commence en 867 à Bagdad, puis chez tout calife dont la garde ou la légitimité s'y prête (au plus une fois tous les 40 ans).

- Jauges : **colère de la garde** et **force du palais**.
- Étapes : les soldes, deux commandants rivaux, l'armée du calife, le jour de la revue.
- La nuit où la colère déborde, la garde dépose le calife au profit de son héritier. Le récit suit le siège.
- Trois fins : garde brisée (guerre), garde apprivoisée (serment et terres), calife en cage.
- Les terres ne changent pas de maison : la fondation du Dar par l'IA n'est pas gênée.

## Le Mahdi

**Avant** (893-908). Abu Abdallah prêche chez les Kutama. Le souverain de Kairouan porte le récit ; le calife de Bagdad poursuit l'imam caché. Une jauge commune, la **prédication**, règle l'armée du soulèvement (E-089) : 0,6 à 1,4 fois. Sous 10, le soulèvement attend un an. Le prêcheur du récit est le commandant du Mahdi.

**Pendant.** La guerre existante, inchangée hors taille d'armée.

**Après** la victoire. Jauges : **foi des Kutama** (s'use) et **paix de l'Ifriqiya**. Ce qui plaît à l'une fâche souvent l'autre.

1. La promesse : l'appel à la prière, le partage, les doutes d'Abu Abdallah, sa mort ou son pardon, l'enfant Mahdi.
2. La ville : fondation de Mahdia, greniers, porte de fer ; Bagdad, les Qarmates, l'Égypte, la flotte.
3. La succession : cacher ou annoncer la mort du Mahdi.
4. L'Homme à l'âne : une rumeur, puis une vraie guerre pour le royaume. Son armée dépend des deux jauges. Les greniers, les murs, la fidélité d'Abu Abdallah et l'état des villes comptent. S'il perd, la maison du Mahdi gagne un bonus durable ; s'il gagne, elle part en exil avec ses droits.

Foi à 15 : les Kutama rentrent chez eux et leur bonus disparaît.

**Ailleurs.** Tout souverain musulman, comte compris, peut recevoir un missionnaire. À la victoire du Mahdi, un joueur musulman peut continuer la partie à sa place.

## Règles

- Un évènement de récit donne toujours au moins un choix gratuit.
- Un récit finit toujours : siège perdu, guerre finie, ou date limite.
- Les textes se corrigent dans les générateurs, puis `check_regen`.

## La famille des califes (0.14.0)

Demande de Malek : des récits propres aux Almohades, aux Omeyyades de Cordoue avec les malikites, et une voie ouverte à tous. Une base commune (`story_lib.py` : fenêtre, jauges, visages, battements, décisions, objets), trois histoires distinctes.

| Récit | Qui | Jauges | Temps | Fins |
| --- | --- | --- | --- | --- |
| Le rêve du califat | Tout souverain ou aventurier | Renommée, Droit | Rumeur, étendard, jeune califat | Dynastie de califes, imam sans trône, oubli |
| Le calife de Cordoue | Omeyyades (dynastie 597), `k_andalusia` | Faveur des malikites, Éclat de Cordoue | Émirat, califat, secrétaire | Siècle d'or, ou fitna et taïfas |
| Les Almohades | Siège `d_masmudi` | Ferveur du credo, Loyauté des tribus | Montagne, fondateur, héritiers | Unité, provinces perdues, ou renoncement au Mahdi |

Les jauges se contrarient : ce qui plaît aux savants ternit la ville, ce qui instruit le calife éteint le credo. À Cordoue et chez les Almohades, la somme des deux décide de la fin (110).

Le récit almohade ne remplace pas celui du jeu (`story_almohad_invasion`), qui garde les guerres, la mort d'Ibn Tumart et Marrakech. Il s'y ajoute et suit le siège.

Suite prévue : allonger « Le Mahdi » (guerre vue de Kairouan, conquête de l'Égypte et fondation du Caire) et « La garde turque » (décisions, complot, combats du palais).

## Le Mahdi et la garde allongés (0.15.0)

Vérification des cinq récits. Corrigé : thé remplacé (inconnu en Occident musulman à ces dates), Tinmal après 1124 seulement, girafe, origine d'Ibn Hafsun, dates d'Ibn Firnas et de Baqi ibn Makhlad, manifeste de Bagdad (1011) ramené à des rumeurs du temps du Mahdi, scène de l'épée et de l'or replacée en Égypte. Les légendes (corbeau du Caire, épée et or) sont racontées comme des légendes. Les bifurcations restent des hypothèses vraisemblables.

**Kairouan.** Jauge « Fermeté de Kairouan » à côté de la prédication. Avant la guerre : Abu al-Abbas prisonnier (évadé en 906), deux décisions à mesures uniques. Pendant : or sous la coupole, Baghaya, fausse victoire, le prince à la tête de l'armée, lettre du prêcheur, le lit du torrent (al-Urbus), le vizir, la fuite aux torches. Après : exil ou Mahdi captif.

**Après la victoire.** Le frère et l'héritier mal présenté, chantiers et prêches en décisions, navire de Cordoue et raid d'Almería (955) qui touche le récit de Cordoue. L'Homme à l'âne vaincu ne clôt plus le récit.

**L'Égypte.** Jauge « Route de l'Égypte », préparation, Jawhar, Ibn Killis, crue basse, archers de Takin. À 60, vraie guerre pour le royaume, avant ou après la révolte. Prise du Nil : prêche, fondation du Caire, départ ou non, vice-roi ziride, al-Azhar, Qarmates, Turcs et Kutama. Fins : âge d'or (foi + paix à 110), règne ordinaire, route non prise. Bagdad apprend la nouvelle et la colère de sa garde monte.

**La garde.** Takin, enfant khazar (futur gouverneur d'Égypte, 910), grandit au palais. Le complot (jauge, quatre alliés possibles, risque mensuel d'être découvert) permet de frapper le premier. Le combat se joue en une nuit : lieu, alliés réellement recrutés, enfant pris en otage, face-à-face selon la jauge. En cage : lettre, second nom sur la monnaie, flacon du médecin, pigeons ; celui qui délivre devient grand émir. Suites après la fin : caserne vide, fils des gardes, lettre du Nil.

## Confréries, sens caché et vie de cour (0.16.0)

| Récit | Qui | Jauges | Voies | Fins |
| --- | --- | --- | --- | --- |
| Soufis | Souverain musulman qui accueille un maître | Ferveur, Confiance des savants | Sobre, ivre, ribat, blâme | Ordre fondé, dispersion, procès |
| Le sens caché | Souverain musulman non ismaélien, comté ou plus | Toile, Secret | Écouter, chasser, vendre | Proclamation, abdication, vallée perdue, dernière porte, départ |
| La Maison des livres | Souverain musulman, par décision | Livres, Éclat | Soirées, livres, reliques | Âge d'or, waqf, oubli |

« Le sens caché » prolonge le visiteur du Mahdi (`oumma_mahdi.0400`) : qui a gardé un cercle secret est choisi en priorité et lit un autre texte. Poignards et garnisons soudoyées par la peur n'arrivent qu'après septembre 1090.

**Sources lues** : al-Nasafi et Nasr II, robes d'honneur, Ibn Attash, Hasan-i Sabbah, Abu Sa'id, hôpitaux (essai de la viande, sortie au poulet). **Anecdotes connues de la tradition, non recontrôlées dans une source** : sandale d'al-Mahdi, clé d'Ibn Khalawayh, quatre cents chameaux d'Ibn Abbad, mille dinars du Livre des chansons, poison de Hunayn, grenade d'Ibn Tulun, Épiphanie du Nil, prix du sang, poignard de Sanjar, élève de Fakhr al-Din Razi. Elles arrivent à des personnages de la partie, jamais à leurs héros d'origine.

Coût : tirages une fois par an, fermés par une variable globale ; un seul souverain IA tiré à la fois ; suites des robes réservées au joueur.

## Les frontières (0.16.0)

Trois récits, 114 évènements, 11 décisions, six casus belli. Générateurs : `tools/gen/v13_frontiers/`, base commune `frontier_common.py`. Chaque récit appartient à un siège (`var:seat`) et passe au nouveau titulaire.

| Récit | Début | Jauges | Guerres | Fins |
| --- | --- | --- | --- | --- |
| La steppe (`oumma_story_steppe`) | Raid des steppes de la mécanique INV-01, qui n'est plus un tirage | Faim des clans, mur | Le khan attaque avec une vraie armée, pour le royaume pillé ou un duché | Khan battu, installé, vainqueur converti, paix des pâturages ; on peut continuer avec le khan |
| Le Taurus (`oumma_story_thughur`) | Un émir tient la Cilicie, la haute Mésopotamie ou Alep face à Constantinople | Zèle, Lamos (échanges), captifs | L'empereur attaque le suzerain ; l'émir peut pousser en Anatolie | Place perdue, tenue, poussée gagnée ou perdue |
| La réponse aux Francs (`oumma_story_franks`) | Des chrétiens autres que l'empereur de Constantinople tiennent Jérusalem | Union des émirs, appel au jihad | Marche sur Jérusalem à 110 ; puis un roi débarque sur la côte | Six fins, dont la trêve, l'habitude et l'empereur qui parlait arabe |

À part : dès qu'une croisade du jeu (`undirected_great_holy_war`, `directed_great_holy_war`) vise un souverain musulman, ce souverain reçoit trois évènements et de vrais renforts, et chaque voisin musulman de rang duc ou plus choisit d'aider ou non.

Sources des scènes dans l'en-tête de chaque générateur. Restent des hypothèses : les effectifs, et toute suite si le joueur gagne ou perd autrement que l'histoire. Le poignard des Assassins est une histoire célèbre, invérifiable.

Coût : départs testés une fois par an avec la condition la moins chère d'abord ; aucune boucle sur tous les souverains hors de ces départs.
