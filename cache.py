import pylibmc

client = pylibmc.Client(["your-elasticache-endpoint:11211"], binary=True)

def cache_set(key, value, ttl=60):
    client.set(key, value, time=ttl)

def cache_get(key):
    return client.get(key)

def cache_flush():
    client.flush_all()
