# Documentation de la démo Redis

Durée cible : **6 à 7 minutes** sur les 15-20 min de l'oral.
Tous les résultats ci-dessous ont été obtenus en exécutant réellement les commandes et scripts du dépôt
(Redis 7.0.15 en local, redis-py 8.1). Les durées et les identifiants de stream varieront chez vous.

## 0. Avant de passer devant le jury (checklist)

- [ ] `docker compose up -d` lancé, `docker ps` montre `redis-demo` et `redisinsight`
- [ ] RedisInsight ouvert sur http://localhost:5540, base ajoutée et connectée
- [ ] `docker exec -i redis-demo redis-cli flushall` puis chargement de `data/seed.redis`
- [ ] Terminal en grande police (Ctrl + « + »), deux fenêtres : CLI et VS Code
- [ ] Wi-Fi inutile : tout est local (images Docker déjà téléchargées)
- [ ] Démo enregistrée (plan B) prête dans un lecteur vidéo, hors ligne
- [ ] Câble HDMI testé ; prévenir l'enseignant si aucun port HDMI

## 1. Installation (slide rapide, 30 s)

```bash
docker compose up -d
docker exec -it redis-demo redis-cli ping      # → PONG
```

À dire : « Redis tient dans un conteneur de quelques Mo, il démarre en une seconde. »

## 2. Jeu de données

```bash
docker exec -i redis-demo redis-cli < data/seed.redis
```

Ce jeu crée 3 événements (`event:1` à `event:3`), l'index `events:all` et le classement `ranking:events`.

## 3. CRUD en alternant CLI et interface graphique

| Étape | CLI (`redis-cli`) | Interface (RedisInsight) |
|---|---|---|
| **Create** | `HSET event:42 title "Conférence Redis" place "Amphi A" date 2026-12-18 price 0 seats 120` → `5` | Montrer que la clé `event:42` apparaît (bouton refresh), type HASH |
| **Read** | `HGETALL event:42` puis `HGET event:42 title` | Cliquer sur la clé : les 5 champs s'affichent |
| **Update** | `HSET event:42 place "Amphi B"` → `0` ; `HINCRBY event:42 seats -1` → `119` | Modifier le champ `place` directement dans l'UI (icône crayon) |
| **Delete** | `DEL event:42` → `1` ; `EXISTS event:42` → `0` | Supprimer une autre clé depuis l'UI (icône corbeille) |

Points à souligner :
- `HSET` renvoie `5` à la création (5 champs ajoutés) et `0` à la mise à jour (aucun champ nouveau) : bonne question de jury.
- `HINCRBY` est **atomique** : deux réservations simultanées ne se marchent pas dessus.
- Tout est stocké comme texte : `price` revient en `'0'` côté Python.

### Commandes bonus (à garder en réserve)

```bash
SET cache:demo "bonjour" EX 30     # → OK
TTL cache:demo                      # → 30 (puis décroît)
ZREVRANGE ranking:events 0 2 WITHSCORES
# → event:2 / 340 / event:1 / 120 / event:3 / 65
```

## 4. Connecteur Python (fin de démo, 2 min)

```bash
cd python
python crud.py
python usecases.py
```

### Résultat attendu de `crud.py`

```
CREATE - HSET        → Créé : event:42
READ - HGETALL       → {'title': 'Conférence Redis', 'place': 'Amphi A', 'date': '2026-12-18', 'price': '0', 'seats': '120'}
                       Titre : Conférence Redis
UPDATE               → {... 'place': 'Amphi B', ... 'seats': '119'}
DELETE               → Existe encore ? False
```

### Résultat attendu de `usecases.py`

```
1. Cache-aside
   CACHE MISS 3 événements en 501.51 ms
   CACHE HIT  3 événements en 0.12 ms
   TTL restant : 30 s
2. Session            → {'user': 'astree', 'role': 'bureau'} | TTL = 1800
3. Classement         → #1 event:2 340 inscrits / #2 event:1 120 / #3 event:3 66
4. File (LIST)        → alice, bob, chloe traités dans l'ordre d'arrivée
5. PUB/SUB            → Reçu : Nouvel événement : Hackathon 24h ! (Abonnés touchés : 1)
6. STREAM             → deux entrées horodatées (inscription alice, annulation bob)
```

Le chiffre à retenir pour le jury : **~500 ms sans cache contre ~0,1 ms avec cache** (la lenteur de la base
d'origine est simulée par un `sleep(0.5)`, il faut le préciser à l'oral).

## 5. Plan B si la démo plante

1. Ne pas chercher à déboguer devant le jury plus de 20 secondes.
2. Basculer sur la vidéo enregistrée.
3. Si Docker ne démarre pas : `redis-server` en local (ou Redis Cloud gratuit) et `redis-cli` suffisent pour le CRUD.

## 6. Questions probables du jury

| Question | Éléments de réponse |
|---|---|
| Redis perd-il les données au redémarrage ? | Non si la persistance est activée : RDB (snapshots) et/ou AOF (journal des écritures). |
| Pourquoi si rapide ? | Données en RAM, structures optimisées en C, exécution des commandes sur un seul thread (pas de verrous), protocole simple. |
| Redis remplace-t-il une base SQL ? | Rarement seul : il complète une base principale (cache, sessions, files). Pas de jointures ni de schéma relationnel. |
| Que se passe-t-il si la RAM est pleine ? | Politique d'éviction (`maxmemory-policy`, ex. `allkeys-lru`) ou erreur d'écriture selon la configuration. |
| Comment passer à l'échelle ? | Réplication (lecture), Sentinel (haute dispo), Cluster (partitionnement sur 16 384 hash slots). |
| Différence avec Memcached ? | Redis offre des structures riches, la persistance, la réplication et le pub/sub ; Memcached reste un cache clé-valeur simple multithread. |
| Licence ? | Voir la note dans `PRESENTATION.md` : elle a changé depuis la définition « BSD » citée dans le sujet. |
