# SecLab billboard CMS (capstone 8b). Private Docker network only, nothing published to the host.
# MODE=asfound : shared admin/admin login, anyone with a session can publish anything (the common real-world gap)
# MODE=hardened: shared login disabled; publish needs the publisher token (stands in for an Entra-issued token after
#                MFA, CA and PIM) AND a manifest signed by the Key Vault key (verified with the pinned public key)
import base64, json, os, secrets, sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

MODE = os.environ.get('MODE', 'asfound')
PUBLISHER_TOKEN = os.environ.get('PUBLISHER_TOKEN', '')
STORE = '/data/current.json'
sessions = {}
pub = None
if MODE == 'hardened':
    pub = serialization.load_pem_public_key(open('/keys/publisher.pem', 'rb').read())


def log(**kv):
    kv = {'ts': datetime.now(timezone.utc).isoformat(), 'src': 'cms', 'mode': MODE, **kv}
    print(json.dumps(kv), flush=True)


def verify(package):
    try:
        pub.verify(base64.b64decode(package['signature']), package['manifest_json'].encode(), padding.PKCS1v15(), hashes.SHA256())
        return True
    except Exception:
        return False


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)

    def body(self):
        n = int(self.headers.get('Content-Length', 0))
        return json.loads(self.rfile.read(n) or b'{}')

    def do_GET(self):
        if self.path == '/content':
            if os.path.exists(STORE):
                return self.reply(200, json.load(open(STORE)))
            return self.reply(404, {'error': 'no content'})
        self.reply(404, {'error': 'not found'})

    def do_POST(self):
        client = self.client_address[0]
        b = self.body()
        if self.path == '/admin/login':
            user = b.get('user', '')
            if MODE == 'asfound' and user == 'admin' and b.get('password') == 'admin':
                tok = secrets.token_hex(16); sessions[tok] = user
                log(event='login_ok', user=user, client=client)
                return self.reply(200, {'token': tok})
            reason = 'shared admin login disabled: sign in with Entra' if MODE == 'hardened' else 'bad credentials'
            log(event='login_fail', user=user, client=client, reason=reason)
            return self.reply(403, {'error': reason})
        if self.path == '/admin/publish':
            tok = self.headers.get('Authorization', '').removeprefix('Bearer ').strip()
            user = sessions.get(tok) if MODE == 'asfound' else ('publisher' if tok and tok == PUBLISHER_TOKEN else None)
            try:
                m = json.loads(b.get('manifest_json', '{}'))
            except Exception:
                m = {}
            signed = bool(b.get('signature'))
            if not user:
                log(event='publish_denied', user='', client=client, version=m.get('version'), headline=m.get('headline'), signed=signed, reason='not authenticated as a publisher')
                return self.reply(401, {'error': 'not a publisher'})
            if MODE == 'hardened' and not (signed and verify(b)):
                log(event='publish_denied', user=user, client=client, version=m.get('version'), headline=m.get('headline'), signed=signed, reason='unsigned or signature invalid')
                return self.reply(400, {'error': 'manifest must be signed by the publishing key'})
            json.dump({'manifest_json': b.get('manifest_json'), 'signature': b.get('signature')}, open(STORE, 'w'))
            log(event='publish', user=user, client=client, version=m.get('version'), headline=m.get('headline'), signed=signed)
            return self.reply(200, {'published': m.get('version')})
        self.reply(404, {'error': 'not found'})


log(event='start', user='', client='')
ThreadingHTTPServer(('0.0.0.0', 8080), H).serve_forever()
