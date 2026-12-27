"""Sonda: o portal e-Publica de Chapecó responde daqui? Como o aplicativo busca os dados?"""
import re, sys, json, urllib.request, urllib.error
from pathlib import Path
UA = {'User-Agent': 'olho-vivo (projeto civico; github.com/gabrielseibel)'}
OUT = Path('sonda'); OUT.mkdir(exist_ok=True)
def get(u, cab=None, t=60):
    req = urllib.request.Request(u, headers={**UA, **(cab or {})})
    try:
        with urllib.request.urlopen(req, timeout=t) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)
    except Exception as e:
        return None, str(e).encode(), {}
for u in ['https://transparencia.e-publica.net/', 'https://transparencia.e-publica.net/epublica-portal/',
          'https://transparencia.e-publica.net/epublica-portal/#/chapeco/portal',
          'https://www.chapeco.sc.gov.br/', 'https://chapeco.obrasgov.com.br/obras-gov-map/',
          'https://portal.govgestao.com.br/?id=231']:
    s, b, h = get(u)
    print(f'{u} -> {s} {len(b)}B {h.get("Content-Type","")} {b[:200]!r}')
s, b, h = get('https://transparencia.e-publica.net/epublica-portal/')
html = b.decode('utf-8', 'ignore'); (OUT / 'index.html').write_text(html)
for src in sorted(set(re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"', html))):
    u = src if src.startswith('http') else 'https://transparencia.e-publica.net/epublica-portal/' + src.lstrip('/')
    s2, b2, _ = get(u, t=120)
    nome = re.sub(r'[^A-Za-z0-9._-]', '_', src.split('/')[-1].split('?')[0])[:80]
    (OUT / nome).write_bytes(b2)
    txt = b2.decode('utf-8', 'ignore')
    rest = sorted(set(re.findall(r'["\'`](/?(?:rest|api|epublica-portal/rest)[^"\'`\s]{3,140})["\'`]', txt)))
    print(f'JS {u} -> {s2} {len(b2)}B; caminhos rest/api: {len(rest)}')
    for r in rest[:150]: print('   ', r)
