# Alpha locale expérimentale

Prérequis : Python 3.10+, dépôt laboratoire cloné, copie locale intacte de CADRE_JDR_V5, serveur IA compatible OpenAI déjà installé et modèle disponible.

Exemple avec Ollama (remplacer les chemins et le nom du modèle) :

```sh
python play.py --campaign data/test.db --framework /chemin/CADRE_JDR_V5 --model NOM_DU_MODELE
```

Ouvrir http://127.0.0.1:8765 sur le PC. Arrêter avec Ctrl+C. Relancer avec le même fichier de campagne pour retrouver les dialogues. Utiliser uniquement des données fictives.

L'interface écoute uniquement sur la boucle locale. Ne pas publier le port sur Internet. L'accès mobile distant, l'authentification, les fiches interactives, les sauvegardes via interface et les modifications narratives validées restent à développer.

Tests : python -m unittest discover -s tests -v

Ce guide décrit une procédure prévue, non une installation ou un essai réel validé.
