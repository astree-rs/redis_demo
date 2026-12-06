# Redis — Démo « ESEO Events »

Démonstration réalisée pour l'oral de présentation d'une technologie (Redis).
Cas d'usage fictif : l'application d'événements du campus (soirées, forums, hackathons).

## Ce que montre la démo

| Fichier | Contenu |
|---|---|
| `python/crud.py` | CRUD complet sur un `HASH` (`HSET`, `HGETALL`, `HINCRBY`, `DEL`) |
| `python/usecases.py` | Cache-aside (`STRING` + TTL), sessions (`HASH` + `EXPIRE`), classement (`SORTED SET`), file (`LIST`), `PUB/SUB`, `STREAM` |
| `data/seed.redis` | Jeu de données initial (3 événements + classement) |
| `docker-compose.yml` | Redis 7 + RedisInsight (interface graphique) |

## Prérequis

- Docker + Docker Compose
- Python 3.10+

## Lancement

```bash
# 1. Démarrer Redis et RedisInsight
docker compose up -d

# 2. Charger les données de départ
docker cp data/seed.redis redis-demo:/seed.redis
docker exec redis-demo sh -c "redis-cli < /seed.redis"

# 3. Installer le connecteur Python
python -m venv .venv && source .venv/bin/activate    # Windows : .venv\Scripts\activate
pip install -r requirements.txt

# 4. Exécuter la démo
cd python
python crud.py        # partie CRUD
python usecases.py    # cas d'usage
```

- Interface graphique : http://localhost:5540 → « Add Redis database » → `host: redis`, `port: 6379`
  (si RedisInsight est lancé hors Docker : `localhost:6379`)
- CLI : `docker exec -it redis-demo redis-cli`

## Modélisation des clés

| Clé | Type | Rôle |
|---|---|---|
| `event:{id}` | HASH | Fiche d'un événement |
| `events:all` | SET | Index des identifiants d'événements |
| `ranking:events` | SORTED SET | Classement par nombre d'inscrits |
| `cache:events:all` | STRING (TTL 30 s) | Cache de la liste des événements |
| `session:{token}` | HASH (TTL 30 min) | Session utilisateur |
| `queue:inscriptions` | LIST | File d'attente des inscriptions |
| `notifications` | canal PUB/SUB | Notifications temps réel |
| `stream:activity` | STREAM | Journal d'activité |

Convention de nommage : `type:identifiant[:sous-ressource]`.

## Nettoyage

```bash
docker compose down
```
