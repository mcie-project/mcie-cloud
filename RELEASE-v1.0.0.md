# MCIE Cloud 1.0.0 pour Debian 13

Première version : fichiers, partages, agenda et contacts.

- **Fichiers** : dossiers, glisser-déposer, gros fichiers envoyés par morceaux avec reprise, aperçu des images, PDF, sons et vidéos, éditeur de texte et de Markdown.
- **Versions** des fichiers et **corbeille**, avec durée de conservation.
- **Partages** avec des personnes ou des groupes, en lecture ou en modification.
- **Liens publics** avec mot de passe, date de fin, ou dépôt seul (l'invité dépose sans rien voir).
- **Dossier réseau WebDAV** pour Windows, macOS, Linux et téléphones, avec mots de passe d'application.
- Recherche, favoris, étiquettes, commentaires, activité, quotas.
- **Agendas** partagés, répétitions, rappels, import et export ICS, abonnement depuis un téléphone.
- **Contacts** (import et export vCard), **tâches** et **notes**.
- LDAP Synology, OpenLDAP, Active Directory, courriel, API avec jetons.

## Installer

```
unzip mcie-cloud-1.0.0-debian13.zip && cd mcie-cloud-1.0.0 && sudo sh install.sh
```

Portail : `https://IP:10940`, utilisateur `admin`. Ajoutez `--demo` pour des données d'exemple. L'ISO installe Debian 13 et l'application en même temps.

## État des essais

portail, installation et mise à jour testés dans un environnement Debian 13 ; WebDAV testé avec le client Linux `cadaver`. Pas encore testé : Explorateur Windows, Finder, applications mobiles, très gros volumes (plus de quelques Go).
