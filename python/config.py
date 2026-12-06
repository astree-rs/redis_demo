import redis

def get_client() -> redis.Redis:
    """Connexion au Redis local (decode_responses => str au lieu de bytes)."""
    r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)
    r.ping()
    return r

def titre(txt: str) -> None:
    print(f"\n{'=' * 60}\n{txt}\n{'=' * 60}")
