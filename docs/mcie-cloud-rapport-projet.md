> **MCIE Cloud 1.0.0** · Rapport de projet · 23 décembre 2026 · [PDF](pdf/mcie-cloud-rapport-projet.pdf) · [HTML](html/mcie-cloud-rapport-projet.html)

# Le projet MCIE Cloud

## Le but
Donner aux petites structures un espace de fichiers et d'organisation hébergé chez elles, en français, avec un code lisible.

## Sa place dans la famille MCIE
| Projet | Rôle | Port |
|---|---|---|
| MCIE Server | serveur d'entreprise | 10990 |
| MCIE Mail | messagerie et webmail | 10999, 10445 |
| MCIE ITSM | assistance, parc et gestion | 10980 |
| MCIE Supervision | surveillance des serveurs et du réseau | 10970 |
| MCIE Kanban | gestion de projets | 10960 |
| MCIE Visio | visioconférence | 10950 |
| MCIE Cloud | fichiers, agendas et contacts | 10940 |
| MCIE Scolarité | emplois du temps, absences et notes | 10930 |

Chaque application a son port, son compte système et ses données : elles peuvent être installées sur le même serveur.

## Architecture
| Dossier | Rôle |
|---|---|
| `mcsocle/` | socle commun aux applications MCIE : base SQLite, comptes, LDAP / Active Directory, courriel, sauvegardes, serveur HTTPS |
| `appli/` | ce qui est propre à MCIE Cloud |
| `web/` | interface : `socle.js` (commun) et `app.js` (propre à l'application) |

`appli/fichiers.py` contient les dossiers, les droits, les versions et les envois ; `appli/dav.py` le dossier réseau ; `appli/organiseur.py` les agendas, contacts, tâches et notes.

## Pistes pour la suite
- synchronisation des agendas et contacts en CalDAV et CardDAV ;
- application de synchronisation pour Windows ;
- modification à plusieurs d'un document bureautique.
