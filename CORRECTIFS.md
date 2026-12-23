# Problèmes rencontrés et correctifs — évolution du projet MCIE Cloud pour Debian 13

> Ce document retrace les problèmes réellement rencontrés pendant le développement et les essais (Debian 13 en environnement d'essai, navigateurs Chrome, serveurs de laboratoire), leur cause et la correction apportée. Il complète le [CHANGELOG](CHANGELOG.md) et le [rapport de projet](docs/pdf/mcie-cloud-rapport-projet.pdf). Signaler un nouveau problème : [Issues](https://github.com/mcie-project/mcie-cloud/issues) avec le résultat de `sudo mcie-cloud-diagnostic`.

| # | Version | Problème constaté | Cause | Correctif |
|---|---|---|---|---|
| 1 | 1.0.0 | Aucune ISO dans la Release GitHub après la publication | la Release n'était créée qu'à la toute fin du workflow : un test en échec sur le serveur de GitHub (MCIE Cloud : Pillow absent) ou une construction pas encore finie (15 à 25 minutes) ne laissaient rien dans *Releases* | workflow refait : Release créée tout de suite avec les téléchargements, ISO ajoutée à la fin de la construction, tests à part (ils ne bloquent plus l'ISO), relance possible par *Actions › ISO › Run workflow* ; le script de publication s'arrête si l'étiquette est refusée |
| 2 | 1.0.0 | Deux applications MCIE sur le même serveur se gênaient | toutes les premières versions proposaient le même port | un port par application : ITSM 10980, Supervision 10970, Kanban 10960, Visio 10950, Cloud 10940, Scolarité 10930 (option `--port` pour en choisir un autre) |
| 3 | 1.0.0 | Derrière un proxy inverse, le journal et le blocage après 5 essais voyaient tous les clients avec l'adresse 127.0.0.1 | l'adresse du client n'était lue que sur la connexion TCP | l'en-tête `X-Forwarded-For` est pris en compte, seulement quand la connexion vient de 127.0.0.1 ou ::1 |
| 4 | 1.0.0 | Un champ de recherche à liste (personne, matériel…) affichait parfois les résultats d'une frappe précédente | deux réponses du serveur arrivaient dans le désordre | chaque recherche est numérotée ; une réponse périmée est ignorée |
| 5 | 1.0.0 | Nom de fichier et script Windows de publication illisibles pour une application au nom accentué | accents dans les noms de fichiers et dans le `.bat` (page de code de la console Windows) | noms de fichiers et `publier-github.bat` en ASCII |
| 6 | 1.0.0 | Les rappels d'agenda ne partaient pas | conflit de nom de colonne dans la requête des rappels | requête corrigée |
| 7 | 1.0.0 | Cocher un fichier en sélectionnait parfois un autre | case liée à la position dans la liste, pas au fichier | case liée à l'identifiant du fichier |
| 8 | 1.0.0 | La liste « sautait » au début d'un glisser-déposer | la barre de sélection apparaissait pendant le déplacement | la barre n'est plus affichée au début du glisser |
| 9 | 1.0.0 | La vue semaine de l'agenda faisait défiler toute la page | pas de zone de défilement propre | défilement dans la grille, en-têtes fixes |

## Points ouverts

- **Active Directory** et **LDAP Server du Synology** : pas encore essayés sur un vrai contrôleur de domaine ni sur le NAS.
- **ISO** : construite et vérifiée par le kit (images BIOS et UEFI) ; recette prévue sur machine physique et sous VMware Workstation Pro.
- **Version pour Rocky Linux** : prévue, comme pour MCIE Mail.
