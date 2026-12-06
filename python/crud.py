"""CRUD sur un événement ESEO stocké dans un HASH Redis."""
from config import get_client, titre

r = get_client()
KEY = "event:42"

titre("CREATE - HSET")
r.hset(KEY, mapping={"title": "Conférence Redis", "place": "Amphi A",
                     "date": "2026-12-18", "price": 0, "seats": 120})
r.sadd("events:all", 42)
print("Créé :", KEY)

titre("READ - HGETALL / HGET")
print("Tout   :", r.hgetall(KEY))
print("Titre  :", r.hget(KEY, "title"))

titre("UPDATE - HSET / HINCRBY")
r.hset(KEY, "place", "Amphi B")
r.hincrby(KEY, "seats", -1)          # une place réservée (atomique)
print("Après  :", r.hgetall(KEY))

titre("DELETE - DEL / SREM")
r.delete(KEY)
r.srem("events:all", 42)
print("Existe encore ?", bool(r.exists(KEY)))
