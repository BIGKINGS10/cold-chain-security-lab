# SecLab billboard client (attacker and publisher containers). Prints one JSON result line.
#   python client.py login <user> <password>
#   python client.py publish <token|-> <package.json>     package = {"manifest_json": "...", "signature": "..."}
import json, sys, urllib.request, urllib.error

CMS = 'http://cms:8080'


def post(path, obj, token=None):
    req = urllib.request.Request(CMS + path, data=json.dumps(obj).encode(), method='POST', headers={'Content-Type': 'application/json'})
    if token:
        req.add_header('Authorization', f'Bearer {token}')
    try:
        r = urllib.request.urlopen(req, timeout=5); return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'{}')


cmd = sys.argv[1]
if cmd == 'login':
    code, out = post('/admin/login', {'user': sys.argv[2], 'password': sys.argv[3]})
elif cmd == 'publish':
    tok = None if sys.argv[2] == '-' else sys.argv[2]
    code, out = post('/admin/publish', json.load(open(sys.argv[3])), tok)
print(json.dumps({'status': code, **out}))
