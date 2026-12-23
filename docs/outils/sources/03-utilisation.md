---
numero: 3
titre: Utiliser MCIE Cloud au quotidien
sous: Partager, Versions et corbeille, Dossier réseau, Agenda, contacts, tâches et notes, Sauvegarder les fichiers
image: mois.png
---
# Utiliser MCIE Cloud au quotidien

## 1. Partager

| Partage | Pour qui |
|---|---|
| Personne ou groupe | comptes du serveur, en lecture ou en modification |
| Lien public, lecture | toute personne qui a le lien |
| Lien public, dépôt seul | l'invité envoie des fichiers sans voir ceux des autres |

Donnez un mot de passe et une date de fin aux liens publics. L'administrateur peut les rendre obligatoires, ou désactiver les liens. Un fichier déposé dans un dossier partagé compte dans l'espace du propriétaire du dossier.

## 2. Versions et corbeille

Chaque remplacement garde l'ancienne version : 20 au maximum, pendant 90 jours. La corbeille est vidée après 30 jours. Ces durées se changent dans **Réglages › Fichiers**. Versions et corbeille comptent dans l'espace utilisé.

## 3. Dossier réseau

**Mon compte › Dossier réseau** : créez un mot de passe d'application par appareil. Le mot de passe du compte n'est pas accepté.

**Windows** :

```
net use Z: "https://cloud.martinscie.lan:10940/dav/" /user:IDENTIFIANT *
```

Windows exige un certificat qu'il reconnaît. Il refuse aussi les fichiers de plus de 50 Mo par défaut ; pour aller jusqu'à 4 Go, dans une invite de commandes ouverte en administrateur :

```
reg add HKLM\SYSTEM\CurrentControlSet\Services\WebClient\Parameters /v FileSizeLimitInBytes /t REG_DWORD /d 4294967295 /f
net stop webclient & net start webclient
```

**Linux** : `davs://IDENTIFIANT@SERVEUR:10940/dav/` dans le gestionnaire de fichiers. **macOS** : Finder › Aller › Se connecter au serveur. L'Explorateur Windows et le Finder n'ont pas encore été essayés.

## 4. Agenda, contacts, tâches et notes

- **Agendas** : plusieurs par personne, partagés en lecture ou en modification, avec répétitions et rappels. **Agendas… › Abonnement** crée une adresse pour un téléphone.
- **Import** : fichiers ICS (agendas) et vCard (contacts), par exemple depuis Nextcloud, Google ou Outlook. Les répétitions complexes sont simplifiées et signalées.
- **Tâches** par liste, avec échéance. **Notes** en Markdown.

![Agenda](images/mois.png)

## 5. Sauvegarder les fichiers

**La sauvegarde quotidienne contient la base, pas les fichiers**, qui seraient trop volumineux. Copiez les deux sur une autre machine, la base d'abord :

```
sudo mcie-cloud-sauvegarde
sudo rsync -a /var/lib/mcie-cloud/sauvegardes/ utilisateur@smnas01:/volume1/sauvegardes/mcie-cloud/base/
sudo rsync -a /var/lib/mcie-cloud/fichiers/ utilisateur@smnas01:/volume1/sauvegardes/mcie-cloud/fichiers/
```

Pour tout restaurer : recopiez `fichiers/` à sa place, lancez `sudo mcie-cloud-restaurer ARCHIVE`, puis `sudo chown -R mcie-cloud: /var/lib/mcie-cloud/fichiers` et `sudo mcie-cloud-diagnostic`, qui signale les fichiers manquants.
