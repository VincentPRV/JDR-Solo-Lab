# Source officielle de règles existante

Source de production : CADRE_JDR_V5/REGLES/FR_SRD_CC_v5.2.1.pdf
Git blob SHA-1 : 81920f8ee67bd40b078116c76c1ab2857c416718
Taille : 5130470 octets.

Le PDF reste dans le dépôt de production. Aucun contenu de campagne ni PDF n'est recopié dans le laboratoire public.

Installation locale : python -m pip install pypdf
Indexation : python srd_index.py CHEMIN_DU_PDF srd.sqlite
Consultation Python : from srd_index import search

L'index conserve le texte extrait par page physique (numérotation à partir de 1). L'empreinte contrôle l'identité du fichier, pas la qualité de l'extraction. Les tableaux, colonnes et symboles doivent être contrôlés avant validation. La licence et les mentions d'attribution du PDF doivent être conservées lors de toute redistribution.

État : source identifiée ; extraction réelle et contrôle exhaustif non effectués.
