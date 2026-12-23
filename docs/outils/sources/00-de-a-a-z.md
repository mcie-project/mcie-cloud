---
numero: 0
titre: MCIE Cloud de A à Z
sous: Le parcours complet, de la machine vide à l'application en service
image: accueil.png
---
# MCIE Cloud de A à Z

**MCIE Cloud 1.0.0** : fichiers, partages, agenda et contacts, pour **Debian 13 « trixie »**. Un portail web en français, en HTTPS sur le port **10940**, sans dépendance externe : Python 3, SQLite et systemd. Il s'installe par une ISO prête à l'emploi, par un zip sur une Debian 13 existante, ou depuis **MCIE Server 2**.

![MCIE Cloud](images/artwork/banner-1600x420.png)

## 1. Le parcours

| Étape | Quoi | Guide |
|---|---|---|
| 1 | Télécharger ou fabriquer l'ISO, la copier sur une clé USB | 6 |
| 2 | Installer : ISO, zip ou MCIE Server 2 | 1 |
| 3 | Premier démarrage, adresse fixe, mot de passe `admin` | 8 |
| 4 | Première connexion à `https://IP:10940` | 2 |
| 5 | Comptes, annuaire, courriel, double authentification | 4 |
| 6 | Utiliser l'application | guides suivants |
| 7 | Sauvegardes, mises à jour, supervision | 5 |
| 8 | En cas de problème | 7 |

## 2. Ce que fait MCIE Cloud

MCIE Cloud range et partage vos fichiers, avec agendas, contacts, tâches et notes.

- **Fichiers** : dossiers, glisser-déposer, gros fichiers envoyés par morceaux avec reprise, aperçu des images, PDF, sons et vidéos, éditeur de texte et de Markdown.
- **Versions** des fichiers et **corbeille**, avec durée de conservation.
- **Partages** avec des personnes ou des groupes, en lecture ou en modification.
- **Liens publics** avec mot de passe, date de fin, ou dépôt seul (l'invité dépose sans rien voir).
- **Dossier réseau WebDAV** pour Windows, macOS, Linux et téléphones, avec mots de passe d'application.
- Recherche, favoris, étiquettes, commentaires, activité, quotas.
- **Agendas** partagés, répétitions, rappels, import et export ICS, abonnement depuis un téléphone.
- **Contacts** (import et export vCard), **tâches** et **notes**.
- LDAP Synology, OpenLDAP, Active Directory, courriel, API avec jetons.

L'application est écrite en Python 3 et enregistre ses données dans une base SQLite. C'est une **application originale** : elle reprend les grandes idées d'outils comme Nextcloud, sans contenir de code de Nextcloud, et n'est ni affiliée ni approuvée par ses auteurs.

### Ce que MCIE Cloud ne fait pas (version 1.0.0)

- synchronisation des agendas et contacts avec CalDAV et CardDAV : l'agenda s'abonne en lecture (ICS) ;
- application de synchronisation : utilisez le dossier réseau WebDAV ;
- modification de documents Word ou Excel dans le navigateur ;
- chiffrement des fichiers sur le disque : chiffrez le disque du serveur si nécessaire.

**État des essais** : portail, installation et mise à jour testés dans un environnement Debian 13 ; WebDAV testé avec les commandes `curl` et le client Linux `cadaver`. Pas encore testé : Explorateur Windows, Finder, applications mobiles, très gros volumes (plus de quelques Go).

## 3. Les règles d'or

> **Le portail reste sur le réseau local** (ou derrière un VPN). N'ouvrez jamais le port 10940 sur Internet sans protection.

> **Sauvegardez hors du serveur** : une copie quotidienne est faite sur place ; recopiez-la sur un NAS ou un disque externe.

> **Une mise à jour garde tout** : configuration, comptes et données ; une sauvegarde est faite juste avant.

## 4. Où trouver quoi

| Besoin | Où |
|---|---|
| Adresse du portail | `https://IP:10940` (affichée à la fin de l'installation) |
| Vérifier tout | `sudo mcie-cloud-diagnostic` |
| Sauvegarder / restaurer | `sudo mcie-cloud-sauvegarde` · `sudo mcie-cloud-restaurer ARCHIVE` |
| Configuration | `/etc/mcie-cloud/app.json` |
| Données | `/var/lib/mcie-cloud` |
| Journal du service | `sudo journalctl -u mcie-cloud` |
| Signaler un problème | https://github.com/mcie-project/mcie-cloud/issues |

## 5. Ports et sécurité

Le portail (10940/TCP, HTTPS) reste sur le réseau local ou derrière un VPN. Pour des liens publics à l'extérieur, utilisez un certificat reconnu et un proxy inverse.

Mots de passe hachés (PBKDF2), double authentification, protection CSRF, service isolé sans droits.

## 6. Les guides

| N° | Guide | Contenu |
|---|---|---|
| 1 | Installation | Configuration requise, installation sur une Debian 13 existante ou par l'ISO, certificat, mise à jour, désinstallation |
| 2 | Premiers pas | Première connexion, écran d'accueil, menus et réglages de base |
| 3 | Utiliser MCIE Cloud au quotidien | Partager, Versions et corbeille, Dossier réseau, Agenda, contacts, tâches et notes, Sauvegarder les fichiers |
| 4 | Administration, annuaires et sécurité | Comptes et annuaire |
| 5 | Exploitation au quotidien | Commandes, sauvegardes, mises à jour, journaux, supervision, intégration à MCIE Server 2 |
| 6 | Construction de l'ISO | Fabriquer, tester et publier l'ISO Debian 13 de MCIE Cloud |
| 7 | Guide des points critiques | Les blocages réellement rencontrés et les points à surveiller — symptôme, cause, solution |
| 8 | Mise en service | Du premier démarrage à la liste de contrôle finale |

Annexe : **Guide d'installation et de mise à jour**. Manuels : 1 — Installer et mettre en service ; 2 — MCIE Cloud ; 3 — Créer l'ISO.
