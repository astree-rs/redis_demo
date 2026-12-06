"""Cas d'usage 'ESEO Events' : cache, sessions, classement, file, pub/sub, stream."""
import json, time, threading
from config import get_client, titre

r = get_client()

def charger_events():
    ids = sorted(r.smembers("events:all"), key=int)
    return [{"id": i, **r.hgetall(f"event:{i}")} for i in ids]

# 1. CACHE (STRING + TTL) -----------------------------------------------
titre("1. Cache-aside : STRING + TTL")
def events_cache():
    cached = r.get("cache:events:all")
    if cached:
        return json.loads(cached), "CACHE HIT"
    time.sleep(0.5)                       # simule une requête SQL lente
    data = charger_events()
    r.set("cache:events:all", json.dumps(data), ex=30)
    return data, "CACHE MISS"

for _ in range(2):
    t = time.perf_counter()
    data, etat = events_cache()
    print(f"{etat:<10} {len(data)} événements en {(time.perf_counter() - t) * 1000:.2f} ms")
print("TTL restant :", r.ttl("cache:events:all"), "s")

# 2. SESSION (HASH + EXPIRE) --------------------------------------------
titre("2. Session utilisateur : HASH + EXPIRE")
r.hset("session:abc123", mapping={"user": "astree", "role": "bureau"})
r.expire("session:abc123", 1800)
print(r.hgetall("session:abc123"), "| TTL =", r.ttl("session:abc123"))

# 3. CLASSEMENT (SORTED SET) --------------------------------------------
titre("3. Classement des événements : SORTED SET")
r.zincrby("ranking:events", 1, "event:3")    # une inscription de plus
for rang, (ev, score) in enumerate(r.zrevrange("ranking:events", 0, 2, withscores=True), 1):
    print(f"#{rang}  {ev:<10} {int(score)} inscrits")

# 4. FILE DE TÂCHES (LIST) ----------------------------------------------
titre("4. File d'inscriptions : LIST (producteur / consommateur)")
r.delete("queue:inscriptions")
for u in ("alice", "bob", "chloe"):
    r.lpush("queue:inscriptions", json.dumps({"user": u, "event": 1}))
while (job := r.rpop("queue:inscriptions")):
    print("Traitement :", job)

# 5. PUB/SUB ------------------------------------------------------------
titre("5. Notifications temps réel : PUB/SUB")
def abonne():
    p = r.pubsub()
    p.subscribe("notifications")
    for m in p.listen():
        if m["type"] == "message":
            print("Reçu :", m["data"]); break
th = threading.Thread(target=abonne); th.start(); time.sleep(0.3)
print("Abonnés touchés :", r.publish("notifications", "Nouvel événement : Hackathon 24h !"))
th.join()

# 6. STREAM -------------------------------------------------------------
titre("6. Journal d'activité : STREAM")
r.delete("stream:activity")
r.xadd("stream:activity", {"action": "inscription", "user": "alice", "event": "1"})
r.xadd("stream:activity", {"action": "annulation", "user": "bob", "event": "3"})
for sid, champs in r.xrange("stream:activity"):
    print(sid, champs)
