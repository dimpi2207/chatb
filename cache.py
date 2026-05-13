import diskcache
import hashlib
import os

CACHE_DIR = os.path.join(os.path.dirname(__file__), ".cache")
cache = diskcache.Cache(CACHE_DIR)


def _key(prompt: str, model: str) -> str:
    return hashlib.md5(f"{model}:{prompt}".encode()).hexdigest()


def get_cached_response(prompt: str, model: str):
    return cache.get(_key(prompt, model))


def set_cached_response(prompt: str, model: str, response: str):
    cache.set(_key(prompt, model), response, expire=86400)  # 24 hours
