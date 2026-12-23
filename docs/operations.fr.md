# Guide d'exploitation

Comment construire, tester, documenter, déployer et démarrer le système sur une machine propre avec une seule commande (étape F4 du plan, [ADR-0011](adr/0011-packaging-docker-compose.md), exigence NFR-OPS-01), et comment une version est publiée (étape F5 du plan).

!!! note "Modèle du copilote"
    Le service répond en mode replay par défaut : les réponses enregistrées du dépôt, sans identifiant et sans réseau. Un modèle réel se choisit avec les variables d'environnement `DTC_*` (tableau dans `src/digital_thread_copilot/llm/__init__.py`).

## Prérequis

- Docker avec Compose v2 (Docker Desktop sous Windows et macOS, Docker Engine sous Linux). Rien d'autre : Python, les outils et les dépendances sont installés dans l'image.
- Le port 8000 libre sur la machine.
- Aucun identifiant n'est nécessaire.

## La commande unique

Depuis la racine du dépôt (un clone, ou l'archive des sources d'une version) :

```bash
docker compose up --build --wait
```

Cette commande, sans autre étape :

| Action | Où |
| --- | --- |
| Construire : installe les outils figés et le paquet | `Dockerfile`, `python scripts/dev.py install` |
| Tester : lint, contrats d'import, tests unitaires et fonctionnels | `Dockerfile`, `python scripts/dev.py check` |
| Documenter : construit le site de documentation, avertissements traités comme des erreurs | `Dockerfile`, `python -m mkdocs build --strict` |
| Déployer et démarrer : lance le chat web du copilote (`dtc serve`) sur le port 8000 | `compose.yaml`, `Dockerfile` |
| Vérifier : rend la main une fois que la vérification de santé du service passe | `compose.yaml`, `healthcheck` |

Un test qui échoue ou un avertissement de la documentation arrête la construction : la commande échoue alors et rien n'est démarré. La première construction télécharge l'image de base et les dépendances (quelques minutes) ; les suivantes réutilisent le cache.

Ouvrez <http://localhost:8000/> dans un navigateur : le chat web du copilote (voir le [guide de l'utilisateur](user-guide.md)). Arrêtez le service avec :

```bash
docker compose down
```

### Un modèle réel avec Docker { .v3 }

`compose.yaml` transmet au conteneur les réglages `DTC_*` du terminal, ou d'un fichier `.env` placé à côté. Pour un modèle servi par Ollama sur le même ordinateur, écrivez ce `.env` (ignoré par Git), puis relancez la commande unique :
{ .v3 }

```bash
DTC_LLM_MODE=live
DTC_MODEL=qwen3:8b
DTC_BASE_URL=http://host.docker.internal:11434/v1
```

Dans le conteneur, `localhost` désigne le conteneur lui-même : `host.docker.internal` est le nom de votre ordinateur. Sous Linux, Ollama doit aussi écouter sur l'adresse du réseau Docker (`OLLAMA_HOST`). La connexion GitHub Copilot de l'ordinateur n'est pas disponible dans le conteneur : avec Docker, un modèle réel a besoin de `DTC_BASE_URL`.
{ .v3 }

## Intégration continue : le job clean-room

Le workflow `.github/workflows/clean-room.yml` répète le parcours de l'évaluateur à chaque pull request, à chaque modification de `main` et à chaque tag de version : il fait une archive du dépôt avec `git archive` (fichiers commités seulement), l'extrait en dehors du checkout, lance la commande unique, puis appelle la vérification de santé depuis l'extérieur du conteneur. Le job n'est pas un check obligatoire des règles de la branche (décision du 2026-12-02, à revoir à l'étape K1).

## Publication

Un tag de version `v*` poussé sur GitHub lance le même job ; quand il passe, le job `release` publie une GitHub Release avec :

- l'archive des sources du tag (ajoutée par GitHub) ;
- `digital-thread-copilot-image-<tag>.tar.gz` : l'image construite et testée par le job ;
- `digital-thread-copilot-docs-<tag>.zip` : le site de documentation, <span class="v3">construit avec les résultats de test du commit étiqueté</span>.

Un tag avec un tiret, par exemple `v0.2.0-rc.1`, donne une pré-version.

Pour démarrer une version : extrayez son archive des sources et lancez la commande unique ci-dessus depuis le dossier extrait. Pour démarrer l'image publiée sans la reconstruire, depuis le même dossier :

```bash
docker load -i digital-thread-copilot-image-<tag>.tar.gz
docker compose up --wait
```

## Dépannage

- `port is already allocated` : un autre programme utilise le port 8000 ; arrêtez-le, ou arrêtez une exécution précédente avec `docker compose down`.
- La construction s'arrête sur un test : la sortie de Docker montre la vérification qui échoue, comme le ferait `python scripts/dev.py check` en local.
- Sous Windows, les contrats d'import peuvent échouer en local en dehors de Docker (une politique de contrôle des applications peut bloquer le module compilé d'import-linter) ; dans l'image ils tournent sous Linux.
- Sous Windows, `dtc serve` et les tests fonctionnels du chat web peuvent s'arrêter en dehors de Docker avec `DLL load failed while importing cygrpc` (une politique de contrôle des applications bloque grpc, tiré par Chainlit) ; lancez le chat avec la commande unique ci-dessus, qui les exécute sous Linux (décision WIN-AC).
