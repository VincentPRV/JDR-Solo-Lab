# Audit préliminaire — Claude D&D Skill

Source : neuralinitiative/claude-dnd-skill, skills/dnd/scripts. Lecture des fichiers et inventaire des imports et fonctions ; aucun script externe exécuté ni copié dans le moteur.

| Script | Blob | Dépendances et décision proposée |
|---|---|---|
| dice.py | a18e644656ca3e0c600c6e83bbfac345e1a6e864 | Bibliothèque standard, HTTP pour dés physiques. Séparer résolution et transport ; vérifier règles 2024. |
| secret_registry.py | 0ec0f541cbe112463fc1739b1dc555c086c3bd00 | utf8io, analyse texte et rapprochement de noms. Préférer identifiants PNJ stables V5 ; tester connaissances partielles. |
| autosave_checkpoint.py | 07e6395205dbc09c6e6313aec4b165f96a229951 | paths, stdin JSON, compteurs, snapshots. Adapter le déclenchement aux événements du moteur plutôt qu'à un hook fournisseur. |
| campaign_search.py | 20afda10b814a1a77ff760e8ec21a705ea5a7004 | paths, recherche textuelle. Tester recherche ciblée sur SQLite et filtrage des secrets. |

Ces choix sont des hypothèses d'architecture, pas des résultats de tests. Vérifier la licence AGPL avant toute réutilisation de code. Priorité : tests de reprise, connaissance par acteur, sauvegarde transactionnelle, recherche contextuelle. Aucun transfert de campagne réelle dans le dépôt public.
