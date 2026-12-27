"""Exercise the API via the dashboard's HTTP reverse proxy."""
import json
import sys
import urllib.request

base = sys.argv[1].rstrip('/')

def get(path):
    with urllib.request.urlopen(base + path, timeout=10) as response:
        return json.load(response)

assert get('/healthz') == {'status': 'ok'}
assert isinstance(get('/complaints'), list)
assert 'total' in get('/stats')
assert isinstance(get('/stats/timeline'), list)
print('API liveness, complaint storage, and dashboard statistics passed')
