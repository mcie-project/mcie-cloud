# Kit ISO MCIE Cloud 1.0.0

| Fichier | Rôle |
|---|---|
| `construire-iso.sh` | construit `dist/mcie-cloud-1.0.0-debian-13-amd64-netinst.iso` à partir de la netinst Debian 13 officielle |
| `preseed.cfg` | préconfiguration de l'installeur (langue, clavier, réseau, miroir, logiciels, copie de l'application) |
| `reponses.cfg.exemple` | modèle d'installation sans questions : copiez-le en `reponses.cfg` avant de construire l'ISO |
| `mcie/questions.sh`, `mcie/mcie.templates` | écran MCIE avant le partitionnement : présentation et configuration requise |
| `mcie/premier-demarrage.sh`, `mcie/mcie-premier-demarrage.service` | assistant du premier démarrage (clavier, réseau, organisation, mot de passe) |
| `mcie/theme/` | images des menus de démarrage |
| `ISO-RELEASES.md` | où trouver et comment publier l'ISO |

```
sudo apt-get install xorriso cpio gzip curl
bash iso/construire-iso.sh debian-13.X.0-amd64-netinst.iso
```
Trois méthodes d'assemblage sont essayées dans l'ordre ; l'ISO n'est gardée que si elle contient bien les 2 images de démarrage (BIOS et UEFI). Journal : `dist/*.iso.log`. Guide détaillé : `docs/mcie-cloud-06-construction-iso.md`.
