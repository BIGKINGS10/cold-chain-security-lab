# SecLab billboard player (capstone 8b): polls the CMS and "displays" content by writing /screen/screen.html.
# VERIFY=0 (as found): shows whatever the CMS serves.
# VERIFY=1 (hardened): shows content only if signed by the pinned publisher key and newer than the last shown;
#                      otherwise keeps the last good content and logs a rejection (works even if the CMS is owned).
import base64, html, json, os, time, urllib.request
from datetime import datetime, timezone
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

VERIFY = os.environ.get('VERIFY', '0') == '1'
CMS = os.environ.get('CMS', 'http://cms:8080')
pub = serialization.load_pem_public_key(open('/keys/publisher.pem', 'rb').read()) if VERIFY else None
last_version, last_raw = 0, None


def log(**kv):
    print(json.dumps({'ts': datetime.now(timezone.utc).isoformat(), 'src': 'player', 'verify': VERIFY, **kv}), flush=True)


def render(m):
    os.makedirs('/screen', exist_ok=True)
    colour = '#b00020' if 'UNAUTHORISED' in m.get('headline', '').upper() else '#0b1f4b'
    open('/screen/screen.html', 'w').write(
        f'<!DOCTYPE html><html><body style="margin:0;background:{colour};color:#fff;font:48px Segoe UI,Arial;display:flex;'
        f'align-items:center;justify-content:center;height:100vh;text-align:center"><div>{html.escape(m.get("headline", ""))}'
        f'<div style="font-size:24px;margin-top:20px">{html.escape(m.get("body", ""))}</div>'
        f'<div style="font-size:14px;margin-top:40px;opacity:.7">screen {html.escape(m.get("screen", ""))} | version {m.get("version")}</div></div></body></html>')


log(event='start')
while True:
    try:
        raw = urllib.request.urlopen(f'{CMS}/content', timeout=3).read()
        if raw != last_raw:
            last_raw = raw
            pkg = json.loads(raw); m = json.loads(pkg['manifest_json'])
            reason = None
            if VERIFY:
                try:
                    pub.verify(base64.b64decode(pkg.get('signature') or ''), pkg['manifest_json'].encode(), padding.PKCS1v15(), hashes.SHA256())
                except Exception:
                    reason = 'signature missing or invalid'
                if not reason and int(m.get('version', 0)) <= last_version:
                    reason = f'replay: version {m.get("version")} <= {last_version}'
            if reason:
                log(event='rejected', version=m.get('version'), headline=m.get('headline'), reason=reason)
            else:
                render(m); last_version = int(m.get('version', 0))
                log(event='displayed', version=m.get('version'), headline=m.get('headline'), signed=bool(pkg.get('signature')))
    except Exception as e:
        if '404' not in str(e):
            log(event='error', reason=str(e)[:120])
    time.sleep(3)
