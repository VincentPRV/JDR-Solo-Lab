# Audit comparatif externe — première passe statique
Source neuralinitiative/claude-dnd-skill, arbre main f6a1e9bd38e9c2e921cbafa1f25fd3142d6acb1f.
Lecture des imports, signatures et marqueurs d'édition de huit scripts sous skills/dnd/scripts. Aucun code externe exécuté ni copié. Compatibilité fonctionnelle non validée.

| Script | Constat | Décision proposée |
|---|---|---|
| combat.py | Initiative, attaques, maîtrise 2024, dés internes | Étudier fonctions pures ; préserver dés physiques et vérifier SRD FR |
| character.py | ASI historiques 2024, bonus raciaux 2014, repos, CA, progression | Isoler 2024 et tester chaque fonction retenue |
| tracker.py | Effets, durée, concentration, mort, repos ; stockage et affichage couplés | Adapter logique au stockage SQLite |
| xp.py | Multiplicateur de monstres et difficulté ajustée | Ne pas reprendre le calcul de difficulté ; appliquer budgets 2024 et maison |
| calendar.py | Calendrier configurable, avance, repos, tracker | Étudier calculs purs ; conserver échéances causales locales |
| lookup.py | Deux corpus, défaut 2014, mécanismes de repli | Conserver notre source FR exclusive ; étudier recherche approximative |
| migrate_ruleset.py | Migration entre éditions, défaut 2014 si absent | Inutile pour notre campagne strictement 2024 |
| build_srd.py | Sources externes structurées et repli 2014 documenté | Ne pas utiliser comme autorité ; vérifier toute donnée contre PDF FR |

Priorité : intégrer et tester le laboratoire existant ; réutiliser seulement les fonctions qui comblent un besoin observé. Vérifier licence AGPL et attribution avant toute copie. Aucun changement de production. Prochaine étape : lecture détaillée des fonctions combat, character et tracker, tests comparatifs sur cas SRD 2024 FR, puis choix de réutilisation. Ne pas déclarer la compatibilité sur la seule présence de marqueurs 2024.
