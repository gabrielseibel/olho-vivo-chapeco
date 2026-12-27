"""Sonda 2: abre o portal e-Publica de Chapecó num navegador sem tela e anota as chamadas de dados."""
import json, time
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = Path('sonda'); OUT.mkdir(exist_ok=True)
log = []
with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(locale='pt-BR', viewport={'width': 1280, 'height': 900})
    pg = ctx.new_page()
    def resp(r):
        u = r.url
        if 'e-publica.net' in u and '/rest/' in u:
            try: corpo = r.text()[:3000]
            except Exception: corpo = ''
            log.append({'url': u, 'metodo': r.request.method, 'status': r.status, 'post': (r.request.post_data or '')[:1000], 'corpo': corpo})
    pg.on('response', resp)
    pg.goto('https://transparencia.e-publica.net/epublica-portal/#/chapeco/portal', wait_until='networkidle', timeout=120000)
    time.sleep(5)
    pg.screenshot(path=str(OUT / 'portal.png'), full_page=True)
    (OUT / 'portal-texto.txt').write_text(pg.inner_text('body'))
    links = pg.eval_on_selector_all('a[href]', 'els => els.map(e => [e.innerText.trim().slice(0,80), e.getAttribute("href")])')
    (OUT / 'portal-links.json').write_text(json.dumps(links, ensure_ascii=False, indent=1))
    # tenta abrir as páginas de despesa que aparecerem
    for texto, href in links:
        if href and '#/' in href and any(k in (texto + href).lower() for k in ['despesa', 'empenho', 'pagamento', 'licita', 'contrato', 'servidor', 'remunera', 'credor', 'fornecedor']):
            try:
                pg.goto('https://transparencia.e-publica.net/epublica-portal/' + href.lstrip('/') if not href.startswith('http') else href, wait_until='networkidle', timeout=90000)
                time.sleep(4)
                nome = ''.join(c if c.isalnum() else '_' for c in (texto or href))[:40]
                (OUT / f'pg-{nome}.txt').write_text(pg.url + '\n\n' + pg.inner_text('body')[:20000])
            except Exception as e:
                log.append({'erro': str(e), 'href': href})
    (OUT / 'chamadas.json').write_text(json.dumps(log, ensure_ascii=False, indent=1))
    print(len(log), 'chamadas;', len(links), 'links')
    br.close()
