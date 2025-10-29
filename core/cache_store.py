from cachetools import TTLCache

# Simpan token per user di memori (max 1000 user, TTL = 1 jam)
token_cache = TTLCache(maxsize=1000, ttl=3600)

def save_user_token(user_id: str, token_data: dict):
    token_cache[user_id] = token_data

def get_user_token(user_id: str):
    return token_cache.get(user_id)

def delete_user_token(user_id: str):
    if user_id in token_cache:
        del token_cache[user_id]
