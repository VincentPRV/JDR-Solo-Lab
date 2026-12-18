# Audit ciblé des fonctions externes
Source : neuralinitiative/claude-dnd-skill, main, skills/dnd/scripts. Lecture des corps de huit fonctions. Analyse statique uniquement ; aucun code copié ou exécuté. Comparaison documentaire exacte avec le PDF FR restant à faire.

| Fonction | Constat | Décision |
|---|---|---|
| combat.resolve_attack | Tire d20 en interne ; critique double premier terme de notation et dés additionnels | Garder notre entrée physique ; tester critique multi-dés et auto-critique |
| combat.apply_mastery | Nick renvoie un texte sans contrôle de fréquence ; Topple tire le dé cible en interne | Adapter conditions, provenance, durée et suivi |
| character.armor_class | Données d'armures injectables, valeurs par défaut de caractéristiques, classe unique | Adapter données FR ; tester multiclassage et choix de formule |
| character.spend_hit_dice | Plancher 2024 à 1, plafond PV ; ne valide pas nombre ni faces des dés fournis | Valider entrées et dés par classe |
| character.long_rest | Branche 2024 récupère tous les DV ; défaut 2014 | Isoler 2024 ; vérifier conditions de repos et ressources |
| tracker.cmd_concentrate | Remplace nom du sort sans retirer les effets associés dans cette fonction | Transition atomique sort/effets |
| tracker.cmd_saves | Compteurs manuels succès/échec ; pas de traitement direct des 1/20 | Calcul à partir du dé physique et état PV |
| tracker.cmd_rest | Avance le temps, parcourt toutes les entités ; retire concentration et fatigue | Restreindre aux participants réels et vérifier conditions |

Tests candidats : dés physiques hors plage et nombre incorrect ; critique avec plusieurs groupes de dés ; Coup double une fois par tour ; concentration remplacée et effets expirés ; mort sur 1 naturel avec un échec préalable ; 20 naturel à zéro PV ; repos 2024 avec DV épuisés ; repos ne bénéficiant pas aux acteurs absents.
Les cas sont des propositions de tests à confronter au SRD 5.2.1 FR avant validation. Licence externe à vérifier avant copie. Priorité : intégrer le moteur existant et faire une partie fictive, puis adapter les fonctions utiles, sans recoder toutes les règles.
