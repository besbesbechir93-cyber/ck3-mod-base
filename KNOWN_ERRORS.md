# Erreurs connues et risques de conception
Base auditée 0.8.7 (a67cf7bf8e7673493db014a4d48cd5cf94c23825). Ne pas assimiler risque statique à erreur reproduite.
| ID | Statut | Constat / preuve | Contrôle de régression |
|---|---|---|---|
| E-001 | Correction déclarée 0.8.7, non retestée ici | Commit c491e1707170981c1113ccfc4059aec3ff771439 : 0.8.6 observer 867–912, erreur tooltip rang mouvement et bonus de front sans capitale. Garde capitale dans oumma_front_bonus_effect. | Ouvrir mouvements, victoires de personnages sans capitale ; logs 0.8.7 et candidat |
| E-002 | Risque de conception confirmé source | Fatigue annuelle +15 et seuil 100 ; conditions +35 ; durées max et highest_points. Fichiers situation/catalyst_values/effects. | Front sain 30 ans, crise réelle, oscillation, catalyseurs multiples |
| E-003 | Contradiction conceptuelle | Ghazis réduisent pression, phase Sultans exige pression >=55 ; mouvements/indicator_values. | Succès militaire et émergence politique indépendante |
| E-004 | Risque de comptage | realm_size des participants possiblement vassaux et suzerains et attribution à capitale. movement_values. | Fronts multi-royaumes, vassaux et transfert capitale : total non doublé |
| E-005 | Risque de conception | L'unité moyenne des fronts représente stabilité, pas coordination ; Dar bonus d'unité. oumma_values. | Coalition réelle sans conquête ; front périphérique sans biais |
| E-006 | Risque de conception | Décisions de phase donnent modificateurs sans action concrète (appel aide/jihad/madrasa etc.). | Accord réellement accepté, institution construite, guerre/effet démontré |
| E-007 | Risque de conception | Profil société fondé sur compétences et quelques impacts, pas structures. oumma_society_effects. | Infrastructure et personnel effectivement disponibles, vacance/décès |
| E-008 | Risque d'emballement | Crise double probabilité invasion sur fronts steppiques ; dévastation puis catalyseur de crise. | Rétablissement possible après choc, comparaison observer |
| E-009 | Risque à examiner | Générateurs anciens gelés et correctifs 0.5.4 ; régénération indiscriminée peut écraser retouches. tools/gen/FROZEN.md et patchs. | Diff déterministe, génération reproductible et régression 0.8.7 |
Ajouter les preuves d'erreur, fix, test, commit et statut après chaque run. Aucune validation runtime nouvelle lors de création de ce fichier.
