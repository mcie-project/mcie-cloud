# MCIE Cloud 1.0.0 pour Debian 13

**MCIE Cloud : fichiers, partages, agenda et contacts, pour Debian 13 « trixie », avec portail web en français, liaison aux annuaires LDAP Synology, OpenLDAP et Active Directory, et ISO d'installation prête à l'emploi.**
Projet communautaire pour les administrateurs systèmes et réseaux — Serge Martins · Martins & Cie · [inframcie.fr](https://inframcie.fr)

> **MCIE Cloud pour Debian 13** « trixie ». Une **version pour Rocky Linux** est prévue prochainement, comme pour MCIE Mail.

**Dépôt** : [https://github.com/mcie-project/mcie-cloud](https://github.com/mcie-project/mcie-cloud) · **ISO** : [Releases](https://github.com/mcie-project/mcie-cloud/releases) · **Problèmes** : [Issues](https://github.com/mcie-project/mcie-cloud/issues) · compte GitHub [mcie-project](https://github.com/mcie-project)

![MCIE Cloud](docs/images/artwork/banner-1600x420.png)

## Sommaire

1. [Les sous-projets](#1-les-sous-projets)
2. [Fonctions](#2-fonctions)
3. [Démarrage rapide](#3-démarrage-rapide)
4. [Créer l'ISO](#4-créer-liso)
5. [Documentation (PDF, HTML, Markdown)](#5-documentation-pdf-html-markdown)
6. [Téléchargements](#6-téléchargements)
7. [Arborescence du dépôt](#7-arborescence-du-dépôt)
8. [Ports et sécurité](#8-ports-et-sécurité)
9. [Commandes](#9-commandes)
10. [Contribuer, licence](#10-contribuer-licence)

## Le but du projet

> **Nouveau** : documentation au format MCIE Mail (9 guides, manuels, annexe d'installation et de mise à jour, guide complet, rapport de projet), installation sans questions de l'ISO (`iso/reponses.cfg`), script de fabrication de l'ISO en une commande, historique des problèmes rencontrés ([CORRECTIFS.md](CORRECTIFS.md)).

> Explication complète du projet : **[PROJET.md](PROJET.md)** · rapport de projet : [PDF](docs/pdf/mcie-cloud-rapport-projet.pdf) / [HTML](docs/html/mcie-cloud-rapport-projet.html) · problèmes rencontrés et correctifs : [CORRECTIFS.md](CORRECTIFS.md).

Offrir, sur **Debian 13**, une application de **fichiers, partages, agenda et contacts** auto-hébergée, en français, sans dépendance extérieure : une ISO s'installe sur un PC, un mini-PC ou une machine virtuelle ; un **portail web** pilote tout ; les comptes peuvent venir de l'**annuaire existant** (LDAP Synology, OpenLDAP, Active Directory). MCIE Cloud fait partie de la famille **MCIE** (MCIE Mail, MCIE Server, MCIE ITSM, MCIE Supervision, MCIE Kanban, MCIE Visio, MCIE Cloud) et sert aussi de **support pédagogique** (BTS SIO / SISR).

## 1. Les sous-projets

| Sous-projet | Rôle | Dossier | Adresse |
|---|---|---|---|
| **MCIE Cloud** 1.0.0 | l'application et son portail web | [`mcie-cloud/`](mcie-cloud/) | `https://IP:10940` |
| **ISO MCIE Cloud** | Debian 13 net install + l'application ; assistant du premier démarrage ; installation sans questions | [`iso/`](iso/) | `mcie-cloud-1.0.0-debian-13-amd64-netinst.iso` |
| **Documentation** | 9 guides, 1 annexe, 3 manuels, un guide complet, un rapport de projet : PDF, HTML, Markdown, texte | [`docs/`](docs/) | |

Composants : Debian 13, Python 3 (bibliothèque standard seulement), SQLite, systemd ; `ldap-utils` pour l'annuaire.

## 2. Fonctions

- **Fichiers** : dossiers, glisser-déposer, gros fichiers envoyés par morceaux avec reprise, aperçu des images, PDF, sons et vidéos, éditeur de texte et de Markdown.
- **Versions** des fichiers et **corbeille**, avec durée de conservation.
- **Partages** avec des personnes ou des groupes, en lecture ou en modification.
- **Liens publics** avec mot de passe, date de fin, ou dépôt seul (l'invité dépose sans rien voir).
- **Dossier réseau WebDAV** pour Windows, macOS, Linux et téléphones, avec mots de passe d'application.
- Recherche, favoris, étiquettes, commentaires, activité, quotas.
- **Agendas** partagés, répétitions, rappels, import et export ICS, abonnement depuis un téléphone.
- **Contacts** (import et export vCard), **tâches** et **notes**.
- LDAP Synology, OpenLDAP, Active Directory, courriel, API avec jetons.

**État des essais de la version 1.0.0** : portail, installation et mise à jour testés dans un environnement Debian 13 ; WebDAV testé avec le client Linux `cadaver`. Pas encore testé : Explorateur Windows, Finder, applications mobiles, très gros volumes (plus de quelques Go).

## 3. Démarrage rapide

**Sur un Debian 13 existant :**
```
unzip mcie-cloud-1.0.0-debian13.zip && cd mcie-cloud-1.0.0 && sudo sh install.sh --organisation "Mon entreprise"
```
Ajoutez `--demo` pour des données d'exemple. Portail : `https://IP:10940`, utilisateur `admin`. Relancer `sudo sh install.sh` met à jour une installation existante (données conservées, sauvegarde faite avant).

**Avec l'ISO :** téléchargez-la dans les [Releases](https://github.com/mcie-project/mcie-cloud/releases), copiez-la sur une clé USB (Rufus en mode DD, balenaEtcher, Ventoy) et suivez les écrans.

**Avec MCIE Server 2 :** Centre logiciel › *Applications MCIE* › MCIE Cloud › *Installer*.

## 4. Créer l'ISO

```
sudo apt-get install xorriso cpio gzip curl
bash iso/construire-iso.sh            # télécharge et vérifie la dernière netinst Debian 13
# → dist/mcie-cloud-1.0.0-debian-13-amd64-netinst.iso + .sha256 (démarrage BIOS et UEFI)
```
- **Sans cloner** : `sh telechargements/fabriquer-iso-mcie-cloud.sh` (le kit est inclus dans le script).
- **GitHub Actions** : *Actions › ISO › Run workflow*, ou une étiquette `v*` : l'ISO est jointe à la Release ([iso/ISO-RELEASES.md](iso/ISO-RELEASES.md)).
- **Installation sans questions** : `iso/reponses.cfg.exemple` → `iso/reponses.cfg`.

## 5. Documentation (PDF, HTML, Markdown)

| Document | Pour | PDF | HTML |
|---|---|---|---|
| **Manuel 1 — Installer et mettre en service** | tous | [PDF](docs/pdf/mcie-cloud-manuel-1-installation-iso.pdf) | [HTML](docs/html/mcie-cloud-manuel-1-installation-iso.html) |
| **Manuel 2 — MCIE Cloud** | utilisateurs, administrateur | [PDF](docs/pdf/mcie-cloud-manuel-2-mcie-cloud.pdf) | [HTML](docs/html/mcie-cloud-manuel-2-mcie-cloud.html) |
| **Manuel 3 — Créer l'ISO** | mainteneur | [PDF](docs/pdf/mcie-cloud-manuel-3-creation-iso.pdf) | [HTML](docs/html/mcie-cloud-manuel-3-creation-iso.html) |
| **Rapport de projet** | décideurs, formateurs, communauté | [PDF](docs/pdf/mcie-cloud-rapport-projet.pdf) | [HTML](docs/html/mcie-cloud-rapport-projet.html) |
| **Annexe — Guide d'installation et de mise à jour** | tous | [PDF](docs/pdf/mcie-cloud-annexe-installation-mise-a-jour.pdf) | [HTML](docs/html/mcie-cloud-annexe-installation-mise-a-jour.html) |
| **Guide complet** (tous les guides et l'annexe) | — | [PDF](docs/pdf/mcie-cloud-guide-complet.pdf) | [HTML](docs/html/mcie-cloud-guide-complet.html) |

Guides séparés (Markdown, PDF et HTML dans `docs/`) : [0 MCIE Cloud de A à Z](docs/mcie-cloud-00-de-a-a-z.md) · [1 Installation](docs/mcie-cloud-01-installation.md) · [2 Premiers pas](docs/mcie-cloud-02-premiers-pas.md) · [3 Utiliser MCIE Cloud au quotidien](docs/mcie-cloud-03-utilisation.md) · [4 Administration, annuaires et sécurité](docs/mcie-cloud-04-administration.md) · [5 Exploitation au quotidien](docs/mcie-cloud-05-exploitation.md) · [6 Construction de l'ISO](docs/mcie-cloud-06-construction-iso.md) · [7 Guide des points critiques](docs/mcie-cloud-07-points-critiques.md) · [8 Mise en service](docs/mcie-cloud-08-mise-en-service.md) · [Annexe installation et mise à jour](docs/mcie-cloud-annexe-installation-mise-a-jour.md) · [Rapport de projet](docs/mcie-cloud-rapport-projet.md)

Toute la documentation en un fichier : [`telechargements/mcie-cloud-1.0.0-debian13-documentation-pdf-html.zip`](telechargements/).
Régénérer : `pip install markdown weasyprint pillow` puis `python3 docs/outils/construire.py` (ou `bash docs/outils/construire-telechargements.sh` pour la documentation et les téléchargements).

## 6. Téléchargements

Dossier [`telechargements/`](telechargements/) : zips prêts à installer (aussi joints à chaque Release).

| Fichier | Contenu |
|---|---|
| `mcie-cloud-1.0.0-debian13.zip` | MCIE Cloud prête à installer (avec les guides PDF) |
| `mcie-cloud-iso-kit-1.0.0-debian13.zip` | kit de création de l'ISO |
| `fabriquer-iso-mcie-cloud.sh` | script autonome de création de l'ISO (kit inclus) |
| `mcie-cloud-1.0.0-debian13-documentation-pdf-html.zip` | toute la documentation PDF, HTML, Markdown et texte |
| `mcie-cloud-1.0.0-debian13-guide-installation-mise-a-jour.zip` | guide d'installation et de mise à jour (PDF, HTML, Markdown) |
| `RELEASE-v1.0.0.md` | notes de version pour la Release GitHub |
| `SHA256SUMS` | empreintes de tous les fichiers |

## 7. Arborescence du dépôt

```text
mcie-cloud/
├── README.md · PROJET.md · CHANGELOG.md · CORRECTIFS.md · CONTRIBUTING.md · LICENSE
├── mcie-cloud/             l'application : install.sh, code Python 3, web/
├── iso/                   construire-iso.sh, preseed.cfg, reponses.cfg.exemple, mcie/ (questions, premier démarrage, thème),
│                          ISO-RELEASES.md
├── docs/                  guides .md, html/, pdf/, txt/, images/ (captures, artwork/), outils/ (construire.py, construire-telechargements.sh…)
├── tests/                 tests automatiques : python3 tests/test_*.py
├── telechargements/       zips, script de création de l'ISO, documentation complète, SHA256SUMS
├── publier/               publication sur GitHub (Windows : .bat, Linux : .sh)
└── .github/workflows/     iso.yml (tests, construction de l'ISO, Release)
```

## 8. Ports et sécurité

Le portail (10940/TCP, HTTPS) reste sur le réseau local ou derrière un VPN. Pour des liens publics à l'extérieur, utilisez un certificat reconnu et un proxy inverse.

Mots de passe hachés (PBKDF2), double authentification, protection CSRF, service isolé sans droits.

| Port | Service | Ouvert sur Internet |
|---|---|---|
| **10940** | portail MCIE Cloud (HTTPS) | **non** : réseau local ou VPN |
| 22 | SSH | **jamais** : réseau local ou VPN |

Les autres applications MCIE ont chacune leur port : ITSM 10980, Supervision 10970, Kanban 10960, Visio 10950, Cloud 10940, Scolarité 10930, MCIE Server 10990, MCIE Mail 10999.

## 9. Commandes

```text
sudo mcie-cloud-diagnostic                  # vérification complète
sudo mcie-cloud-sauvegarde                  # sauvegarde immédiate (une par jour automatiquement)
sudo mcie-cloud-restaurer ARCHIVE           # restauration
sudo mcie-cloud-certificat CERT CLE         # certificat reconnu (Let's Encrypt…)
sudo sh install.sh [--port P] [--demo]    # installation, mise à jour, réparation
sudo journalctl -u mcie-cloud -n 50         # journal du service
```

## 10. Contribuer, licence

Dépôt : [https://github.com/mcie-project/mcie-cloud](https://github.com/mcie-project/mcie-cloud) — signaler un problème : [Issues](https://github.com/mcie-project/mcie-cloud/issues).

Voir [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) et [CORRECTIFS.md](CORRECTIFS.md). Joignez le résultat de `sudo mcie-cloud-diagnostic` (il ne contient aucun mot de passe).

**Licence** : MIT ([LICENSE](LICENSE)). MCIE Cloud est une application originale, écrite pour ce projet, sans code d'autres logiciels du même domaine ; elle n'est ni affiliée ni approuvée par leurs auteurs.

## Publier sur GitHub (mainteneur)

Le dossier [`publier/`](publier/) dépose une nouvelle version dans le profil **mcie-project** avec **Git seulement** (aucun autre outil) :

| Système | Commande |
|---|---|
| Windows | mettre `publier-github.bat`, `publier-github.sh` et `MCIE-Cloud-1.0.0-Debian13-depot-github-final.zip` dans un même dossier, puis **double-cliquer** sur `publier-github.bat` (il utilise le Git Bash installé avec Git pour Windows) |
| Linux / macOS | `sh publier-github.sh MCIE-Cloud-1.0.0-Debian13-depot-github-final.zip` |

Le dépôt doit exister (https://github.com/new : propriétaire `mcie-project`, nom `mcie-cloud`, Public, **sans** README ni licence). Le script clone le dépôt, remplace les fichiers par ceux du zip dans un **nouveau commit** (historique conservé), pose l'étiquette `v1.0.0` et pousse. La connexion à GitHub s'ouvre dans le navigateur sous Windows ; sous Linux, git demande l'utilisateur et un jeton d'accès (cases `repo` et `workflow`). L'étiquette lance le workflow **ISO** : la Release « MCIE Cloud v1.0.0 pour Debian 13 » est créée avec l'ISO et les fichiers de `telechargements/`.

**Nouvelle version** : changez `VERSION="…"` dans `mcie-cloud/install.sh` (et dans le code de l'application), ajoutez-la dans `CHANGELOG.md` avec un fichier `RELEASE-vX.Y.Z.md`, lancez `bash docs/outils/construire-telechargements.sh`, puis faites le zip du dépôt et publiez-le comme ci-dessus.
