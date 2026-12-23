# Contribuer à MCIE Cloud

- Signalez un problème dans les [Issues](https://github.com/mcie-project/mcie-cloud/issues) avec la version de Debian et le résultat de `sudo mcie-cloud-diagnostic`. Relisez-le avant : il contient votre nom de machine et vos adresses IP.
- Proposez une amélioration par une *pull request* : un sujet par demande, textes en français.
- Avant d'envoyer : `python3 tests/test_app.py` et `bash -n mcie-cloud/install.sh`.
- L'application doit rester sans dépendance externe (Python 3 standard uniquement) et sans appel à un site extérieur.
- `mcsocle/` est commun à plusieurs applications MCIE : une correction de ce dossier est à reporter dans les autres dépôts.
