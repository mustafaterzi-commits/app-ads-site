#!/usr/bin/env python3
"""rizeteknoloji.com.tr sayfalarını üretir: şablon + çeviri JSON'undan dil başına statik HTML.

  python3 _src/build.py

Kaynaklar: _src/template.html (sayfa şablonu), _src/strings.json (dil başına metin), bu dosyadaki APPS listesi.
Çıktı: index.html (İngilizce, kök), <dil>/index.html, sitemap.xml, apps/index.html (sosyal medya bio linki, _src/links.html).
Yayın: GitHub Pages main dalının kökünü yayınlar; commit + push = canlı. `_src/` alt çizgiyle başladığı için yayınlanmaz.
Yazı tipleri fonts/ altında, kendi sunucumuzdan (Google Fonts'a istek gitmesin: ziyaretçi IP'si / GDPR).

Bir uygulama Google Play'e çıkınca: APPS'te o satırın `live` değerini True yap, betiği çalıştır.
Yeni dil: strings.json'a aynı anahtarlarla bir blok ekle, betiği çalıştır.
"""
import datetime, hashlib, html, json, os, sys

import guides

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
BASE = 'https://rizeteknoloji.com.tr'

# Uygulama sitelerinin dil sayfaları: ana sitenin o dildeki sayfasından bağlantı doğrudan oraya gider; sitede o dil
# yoksa köke (kök sayfa tarayıcı diline göre kendisi yönlendirir). Alt alan adları ana sitedeki dil seçimini
# göremez (localStorage alan adına özel), dili bağlantı taşır. Words'te Hollandaca tanıtım sayfası yok.
_LANG_DIRS = {'tr': 'tr/', 'pt-BR': 'pt-br/', 'de': 'de/', 'es': 'es/', 'fr': 'fr/', 'nl': 'nl/', 'hi': 'hi/'}
SITE_PATHS = {'tv': _LANG_DIRS, 'cam': _LANG_DIRS, 'player': _LANG_DIRS, 'vault': _LANG_DIRS, 'beam': _LANG_DIRS,
              'words': {k: v for k, v in _LANG_DIRS.items() if k != 'nl'}, 'surf': _LANG_DIRS}

# (kimlik, ad, simge, site, paket, live, etiketler). {…} etiketleri strings.json'dan çevrilir.
APPS = [
    ('tv', 'Wavvy TV Plus', 'wavvy-tv-plus.webp', 'https://wavvytvplus.com/', 'com.wavvy.tvplus', True,
     ['Android TV', 'Fire TV', '{phone}', '{tablet}', '{langs43}']),
    ('cam', 'Wavvy IP Camera', 'wavvy-cam.webp', 'https://cam.rizeteknoloji.com.tr/', 'com.wavvy.cam', True,
     ['Android TV', '{phone}', '{tablet}', 'RTSP · ONVIF']),
    ('player', 'Wavvy Player', 'wavvy-player.webp', 'https://player.rizeteknoloji.com.tr/', 'com.wavvy.player', True,
     ['Android TV', '{phone}', '{tablet}', 'MKV · 4K · SMB']),
    ('vault', 'Wavvy Vault', 'wavvy-vault.webp', 'https://vault.rizeteknoloji.com.tr/', 'com.wavvy.vault', True,
     ['{phone}', '{tablet}', '{offline}']),
    ('beam', 'Wavvy Beam', 'wavvy-beam.webp', 'https://beam.rizeteknoloji.com.tr/', 'com.wavvy.beam', True,
     ['{phone}', '{tablet}', 'Android TV', 'Chromecast · DLNA']),
    ('words', 'Wavvy Words', 'wavvy-words.webp', 'https://words.rizeteknoloji.com.tr/', 'com.wavvy.words', True,
     ['{phone}', '{tablet}', 'A1 → C2']),
    ('surf', 'Wavvy Surf', 'wavvy-surf.webp', 'https://surf.rizeteknoloji.com.tr/', 'com.wavvy.surf', True,
     ['Android TV', 'Google TV', '{adblock}']),
]

# Amazon Appstore'da da yayında olanlar (Fire TV). TV Plus 2026-11-20'de yayına girdi (ASIN B0HRSSWND1).
# iPhone ve LG henüz yayında DEĞİL: sitede "var" denmez, ancak "yakında" (sahip 2026-11-20).
AMAZON = {'tv': 'https://www.amazon.com/dp/B0HRSSWND1', 'cam': 'https://www.amazon.com/dp/B0GX32JMR7',
          'player': 'https://www.amazon.com/dp/B0GXD83RJR'}


def apps_ld():
    """Şirketin uygulamaları (arama ve yapay zekâ için): her uygulama kendi sitesi + mağaza kayıtlarıyla."""
    out = []
    for aid, name, icon, site, pkg, live, _ in APPS:
        if live:
            play = 'https://play.google.com/store/apps/details?id=' + pkg
            out.append({'@type': 'SoftwareApplication', '@id': site + '#app', 'name': name, 'url': site, 'applicationCategory': 'MobileApplication',
                        'operatingSystem': 'Android, Fire OS' if aid in AMAZON else 'Android', 'installUrl': play,
                        'sameAs': [play] + ([AMAZON[aid]] if aid in AMAZON else []),
                        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'publisher': {'@id': BASE + '/#org'}})
    return ',\n '.join(json.dumps(x, ensure_ascii=False) for x in out)

# Sosyal medya bio linki apps/index.html (_src/links.html, yalnız İngilizce): sosyal medya planındaki sıra, tek satırlık metin.
# Play linkleri sayfada ?s=<platform> ile utm_source alır; yayında olmayan uygulama kendi sitesine gider.
LINKS = [
    ('cam', 'All your IP cameras on your phone and TV. Any brand, one app.'),
    ('beam', 'Send photos, videos and links from your phone to your TV.'),
    ('vault', 'Passwords, PINs and cards that never leave your phone.'),
    ('tv', 'A clean player for your own playlists, on phone, Android TV and Fire TV.'),
    ('player', 'Plays every video file, from your phone, NAS or PC.'),
    ('words', 'Learn English with a crossword in your own language.'),
    ('surf', 'The web on your TV, without the ads. Your remote is the mouse.'),
]

# Her uygulamanın ne yaptığını gösteren küçük ekran çizimi (160×100, süs; ekran okuyucudan gizli).
_ROW = ('<rect x="12" y="{y}" width="136" height="20" rx="5" fill="#fff" opacity=".07"/>'
        '<rect x="18" y="{y4}" width="12" height="12" rx="3.5" fill="{c}"/>'
        '<rect x="36" y="{y8}" width="58" height="4" rx="2" fill="#fff" opacity=".3"/>'
        '<g fill="#fff" opacity=".75"><circle cx="124" cy="{y10}" r="1.6"/><circle cx="130" cy="{y10}" r="1.6"/>'
        '<circle cx="136" cy="{y10}" r="1.6"/><circle cx="142" cy="{y10}" r="1.6"/></g>')


def _vault():
    rows = ''.join(_ROW.format(y=y, y4=y + 4, y8=y + 8, y10=y + 10, c=c)
                   for y, c in ((14, '#7d93ad'), (40, '#ffc233'), (66, '#7d93ad')))
    return '<rect width="160" height="100" fill="#0a1226"/>' + rows


def _surf():
    # TV tarayıcı: adres çubuğu, kalkan rozeti, sayfa blokları, üstünde imleç; reklam yeri çizili (engellendi).
    return ('<rect width="160" height="100" fill="#071a2e"/>'
            '<rect x="10" y="9" width="104" height="11" rx="5.5" fill="#fff" opacity=".14"/>'
            '<rect x="17" y="13" width="44" height="3" rx="1.5" fill="#fff" opacity=".55"/>'
            '<path d="M128 8l9 3v6c0 5-4 8-9 10-5-2-9-5-9-10v-6z" fill="#22c58b"/>'
            '<path d="M124 17l3 3 5-6" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            '<rect x="10" y="28" width="66" height="40" rx="4" fill="#0f6fb8"/><path d="M38 40v16l13-8z" fill="#fff"/>'
            '<rect x="84" y="28" width="66" height="18" rx="4" fill="none" stroke="#ff6b6b" stroke-width="1.4" stroke-dasharray="3 3" opacity=".8"/>'
            '<path d="M111 33l12 8M123 33l-12 8" stroke="#ff6b6b" stroke-width="1.6" stroke-linecap="round" opacity=".85"/>'
            '<rect x="84" y="52" width="58" height="4" rx="2" fill="#fff" opacity=".3"/>'
            '<rect x="84" y="61" width="44" height="4" rx="2" fill="#fff" opacity=".2"/>'
            '<rect x="10" y="76" width="140" height="4" rx="2" fill="#fff" opacity=".16"/>'
            '<rect x="10" y="85" width="96" height="4" rx="2" fill="#fff" opacity=".16"/>'
            '<path d="M62 56l0 17 4.5-4 3.5 7.5 3-1.4-3.4-7.3 6-.6z" fill="#fff" stroke="#071a2e" stroke-width="1.2" stroke-linejoin="round"/>')


def _words():
    fills = {'c': '#d3e6e1', 'ok': '#e2f0dc', 's': '#ffe3a8', 'cur': '#ffc04a'}
    grid = [['c', 'c', 'c', 'c', 'c'],
            ['c', ('ok', 'S'), ('ok', 'E'), ('ok', 'A'), ('ok', 'T')],
            ['c', ('s', 'P'), ('s', 'A'), 'cur', ('ok', 'E')]]
    out = ['<rect width="160" height="100" fill="#f6f1e4"/>',
           '<g stroke="#2a3b3a" stroke-width=".7" font-family="system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif" '
           'font-weight="700" font-size="11" text-anchor="middle">']
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            kind, ch = cell if isinstance(cell, tuple) else (cell, '')
            x, y = 25 + c * 22, 17 + r * 22
            out.append(f'<rect x="{x}" y="{y}" width="22" height="22" fill="{fills[kind]}"/>')
            if ch:
                out.append(f'<text x="{x + 11}" y="{y + 15}" stroke="none" fill="{"#2f7d3b" if kind == "ok" else "#1f2a2a"}">{ch}</text>')
    out.append('</g>')
    return ''.join(out)


SCENES = {
    'tv': ('<rect width="160" height="100" fill="#0a1226"/><circle cx="16" cy="15" r="4" fill="#1f4fd8"/>'
           '<rect x="25" y="13" width="36" height="4" rx="2" fill="#fff" opacity=".16"/>'
           '<rect x="12" y="30" width="41" height="38" rx="5" fill="#1f4fd8"/>'
           '<rect x="9.5" y="27.5" width="46" height="43" rx="7" fill="none" stroke="#ffc233" stroke-width="1.6"/>'
           '<path d="M28 41v16l13-8z" fill="#fff"/><rect x="60" y="30" width="41" height="38" rx="5" fill="#9248a6"/>'
           '<rect x="107" y="30" width="41" height="38" rx="5" fill="#fff" opacity=".16"/>'
           '<rect x="12" y="80" width="95" height="4" rx="2" fill="#fff" opacity=".16"/>'
           '<rect x="12" y="89" width="62" height="4" rx="2" fill="#fff" opacity=".16"/>'),
    'cam': ('<defs><pattern id="ns" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<rect width="4" height="8" fill="#1c2748"/></pattern></defs>'
            '<rect width="160" height="100" fill="#0a1226"/>'
            '<rect x="6" y="6" width="72" height="42" rx="3" fill="#8ec5ee"/><path d="M6 29.5h72V45a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3z" fill="#5f9a57"/>'
            '<circle cx="72" cy="12" r="2.4" fill="#ff4d4d"/>'
            '<rect x="82" y="6" width="72" height="42" rx="3" fill="#1b2a52"/><path d="M82 32h72v13a3 3 0 0 1-3 3H85a3 3 0 0 1-3-3z" fill="#27324a"/>'
            '<circle cx="140" cy="16" r="4" fill="#f4e7b0"/>'
            '<rect x="6" y="52" width="72" height="42" rx="3" fill="#d9c6a4"/><path d="M6 72h72v19a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3z" fill="#a8845c"/>'
            '<rect x="82" y="52" width="72" height="42" rx="3" fill="#141c33"/><rect x="82" y="52" width="72" height="42" rx="3" fill="url(#ns)"/>'
            '<g fill="#000" opacity=".45"><rect x="10" y="41" width="18" height="3" rx="1.5"/><rect x="86" y="41" width="18" height="3" rx="1.5"/>'
            '<rect x="10" y="87" width="18" height="3" rx="1.5"/><rect x="86" y="87" width="18" height="3" rx="1.5"/></g>'),
    'player': ('<defs><linearGradient id="pl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4b2c92"/>'
               '<stop offset=".75" stop-color="#0a1226"/></linearGradient></defs>'
               '<rect width="160" height="100" fill="url(#pl)"/><circle cx="80" cy="40" r="14" fill="#fff" opacity=".18"/>'
               '<path d="M75.5 33v14l11.5-7z" fill="#fff"/><rect x="45" y="68" width="70" height="7" rx="2.2" fill="#000" opacity=".55"/>'
               '<rect x="13" y="86" width="134" height="3" rx="1.5" fill="#fff" opacity=".22"/>'
               '<rect x="13" y="86" width="56" height="3" rx="1.5" fill="#ffc233"/>'),
    'vault': _vault(),
    'beam': ('<rect width="160" height="100" fill="#0a1226"/>'
             '<rect x="18" y="22" width="26" height="56" rx="5" fill="#6a2f0a" stroke="#fff" stroke-opacity=".8" stroke-width="1.8"/>'
             '<g fill="none" stroke="#ffc233" stroke-width="1.8" stroke-linecap="round"><path d="M52.95 45.05a7 7 0 0 1 0 9.9"/>'
             '<path d="M57.19 40.81a13 13 0 0 1 0 18.38"/><path d="M61.44 36.56a19 19 0 0 1 0 26.88"/></g>'
             '<rect x="74" y="22" width="74" height="46" rx="4" fill="#b84e0c"/>'
             '<rect x="100" y="72" width="22" height="3.5" rx="1.75" fill="#fff" opacity=".35"/><path d="M105.5 37v16l13-8z" fill="#fff"/>'),
    'words': _words(),
    'surf': _surf(),
}

GP = '<svg aria-hidden="true"><use href="#gp"/></svg>'
AMZ = '<svg aria-hidden="true"><use href="#amz"/></svg>'


def esc(s):
    return html.escape(s, quote=False)


def img_url(name):
    # İçerik özetli adres: ikon değişince adres de değişir, tarayıcı önbelleği eski resmi göstermez (2026-10-19).
    with open(os.path.join(ROOT, 'img', name), 'rb') as f:
        return f'/img/{name}?v={hashlib.sha256(f.read()).hexdigest()[:8]}'


def att(s):
    return html.escape(s, quote=True)


def tile(app, t, code):
    aid, name, icon, site, pkg, live, tags = app
    site += SITE_PATHS.get(aid, {}).get(code, '')
    tag_html = ''.join(f'<li>{esc(x.format(**t))}</li>' for x in tags)
    play = (f'<a class="btn white sm" href="https://play.google.com/store/apps/details?id={pkg}&amp;hl={t["play_hl"]}">{GP}Google Play</a>'
            if live else '')
    if aid in AMAZON:
        play += f'<a class="btn white sm" href="{AMAZON[aid]}">{AMZ}Amazon Appstore</a>'
    label = t['live_amz'] if aid in AMAZON else t['live'] if live else t['soon']
    status = f'<span class="st{" live" if live else ""}">{esc(label)}</span>'
    wide = ' wide' if aid == 'tv' else ' wide2' if aid == 'surf' else ''
    return (f'    <article class="tile rv{wide}" style="--c:var(--{aid})">\n'
            f'     <div class="txt">\n'
            f'      <div class="top"><img src="{img_url(icon)}" alt="" width="48" height="48" loading="lazy">{status}</div>\n'
            f'      <h3>{name}</h3>\n'
            f'      <p>{esc(t[aid])}</p>\n'
            f'      <ul class="tags">{tag_html}</ul>\n'
            f'      <div class="acts">{play}<a class="btn glass sm" href="{site}">{esc(t["site"])}</a></div>\n'
            f'     </div>\n'
            f'     <div class="art"><svg viewBox="0 0 160 100" aria-hidden="true">{SCENES[aid]}</svg></div>\n'
            f'    </article>')


# --- "Gece" tasarımı (2026-12-18): açılıştaki dalgalar, akan şerit, aile turu, son çağrı ---

def shot_url(aid):
    # Uygulama ekranları img/shots/<kimlik>.webp: Google Play'deki güncel mağaza setinden (2026-12-18; TV Plus ve Surf
    # kendi sitelerinden, ikisi de Play setiyle aynı). Mağaza görselleri değişince buradaki dosyayı da yenile.
    return img_url('shots/' + aid + '.webp')


def shot_set(aid):
    # Telefon küçük kopyayı (800 px) indirir. Ekran görüntüsü değişince <kimlik>-800.webp de yenilenir.
    return f"{img_url('shots/' + aid + '-800.webp')} 800w, {shot_url(aid)} 1280w"


def waves_svg():
    """Açılışın arkasında akan dalga çizgileri: iki periyot yan yana, CSS yarısı kadar kaydırıp döngü yapar."""
    def wave(y, amp, period, width=2880):
        d = f'M0 {y}'
        x = 0
        while x < width:
            d += f' C{x + period / 4:.0f} {y - amp} {x + period / 4:.0f} {y - amp} {x + period / 2:.0f} {y}'
            d += f' S{x + period * 3 / 4:.0f} {y + amp} {x + period:.0f} {y}'
            x += period
        return d
    lines = [(150, 34, 480, 1.6, .55), (190, 48, 720, 1.2, .35), (235, 26, 360, 1, .25), (270, 60, 960, 1.4, .3)]
    p1 = ''.join(f'<path d="{wave(y, a, per)}" stroke-width="{w}" opacity="{o}"/>' for y, a, per, w, o in lines[:2])
    p2 = ''.join(f'<path d="{wave(y, a, per)}" stroke-width="{w}" opacity="{o}"/>' for y, a, per, w, o in lines[2:])
    defs = ('<defs><linearGradient id="wg" x1="0" x2="1"><stop offset="0" stop-color="#4df0d0"/>'
            '<stop offset=".5" stop-color="#4f7dff"/><stop offset="1" stop-color="#a28bff"/></linearGradient></defs>')
    return (f'<svg viewBox="0 0 2880 420" preserveAspectRatio="none">{defs}{p1}</svg>'
            f'<svg class="l2" viewBox="0 0 2880 420" preserveAspectRatio="none">{p2}</svg>')


BAND = ['Android TV', 'M3U', 'Xtream Codes', 'Stalker', 'Google TV', 'RTSP', 'ONVIF', 'NVR', 'Fire TV', 'MKV', '4K HDR',
        'SMB · NAS', 'Chromecast', 'DLNA', 'AES-256', 'Autofill', 'A1 → C2', 'AdBlock', 'EPG', 'Multi-View', 'Cloud Sync']


def tour_parts(t, code):
    tabs, shots, caps = [], [], []
    for i, app in enumerate(APPS):
        aid, name, icon, site, pkg, live, tags = app
        site += SITE_PATHS.get(aid, {}).get(code, '')
        tag_html = ''.join(f'<li>{esc(x.format(**t))}</li>' for x in tags)
        tabs.append(f'     <button class="ti" type="button" role="tab" id="t-{aid}" aria-selected="{"true" if i == 0 else "false"}" '
                    f'style="--c:var(--{aid})"><span class="n">{i + 1:02d}</span><img src="{img_url(icon)}" alt="" width="30" height="30">'
                    f'<span class="tn">{name}</span><ul class="tg">{tag_html}</ul><span class="bar"><i></i></span></button>')
        first = i == 0
        shots.append(f'      <img src="{shot_url(aid)}" srcset="{shot_set(aid)}" sizes="(max-width:900px) 92vw, 740px" alt="{att(name)}" width="1280" height="720"'
                     f'{" class=" + chr(34) + "on" + chr(34) if first else ""} loading="{"eager" if first else "lazy"}" decoding="async">')
        play = (f'<a class="btn white sm" href="https://play.google.com/store/apps/details?id={pkg}&amp;hl={t["play_hl"]}">{GP}Google Play</a>'
                if live else '')
        caps.append(f'      <div{"" if first else " hidden"}><p>{esc(t[aid])}</p><div class="acts">{play}'
                    f'<a class="btn glass sm" href="{site}">{esc(t["site"])}</a></div></div>')
    return '\n'.join(tabs), '\n'.join(shots), '\n'.join(caps)


def links_page():
    apps = {a[0]: a for a in APPS}
    icons, rows = [], []
    for aid, line in LINKS:
        _, name, icon, site, pkg, live, _ = apps[aid]
        src = img_url(icon)
        icons.append(f'<img src="{src}" alt="" width="40" height="40">')
        if live:
            href = (f'https://play.google.com/store/apps/details?id={pkg}&amp;referrer='
                    'utm_source%3Dlinkinbio%26utm_medium%3Dsocial')
            link, cls, act = f'href="{href}" data-pkg="{pkg}"', '', f'{GP}Get it on Google Play'
        else:
            link, cls, act = f'href="{site}"', ' soon', 'Coming soon · Website'
        rows.append(f'  <li><a class="app{cls}" {link} style="--c:var(--{aid})">'
                    f'<img src="{src}" alt="" width="52" height="52"><h2>{name}</h2><p>{esc(line)}</p>'
                    f'<span class="act">{act}</span></a></li>')
    with open(os.path.join(SRC, 'links.html'), encoding='utf-8') as f:
        page = f.read().replace('{{icons}}', ''.join(icons)).replace('{{rows}}', '\n'.join(rows))
    out = os.path.join(ROOT, 'apps', 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'links  {os.path.relpath(out, ROOT)}')


def root_script(strings):
    """Kök sayfa: dil seçilmemişse tarayıcı diline uyan sayfaya bir kez yönlendirir (eski EN/TR otomatiğinin karşılığı)."""
    m = {}
    for code, t in strings.items():
        if code == 'en':
            continue
        m[code.lower()] = t['path']
        m.setdefault(code.split('-')[0].lower(), t['path'])
    return ('<script>(function(){var m=' + json.dumps(m, separators=(',', ':')) +
            ',s=null;try{s=localStorage.getItem("lang")}catch(e){}'
            'var l=(s||navigator.language||"").toLowerCase(),p=m[l]||m[l.split("-")[0]];'
            'if(p)location.replace(p)})();</script>')


def main():
    with open(os.path.join(SRC, 'strings.json'), encoding='utf-8') as f:
        strings = json.load(f)
    with open(os.path.join(SRC, 'template.html'), encoding='utf-8') as f:
        template = f.read()

    keys = set(strings['en'])
    for code, t in strings.items():
        if set(t) != keys:
            sys.exit(f'{code}: anahtarlar İngilizce ile aynı değil: {sorted(set(t) ^ keys)}')

    hreflang = '\n'.join(f'<link rel="alternate" hreflang="{c}" href="{BASE}{t["path"]}">' for c, t in strings.items())
    hreflang += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}/">'
    today = datetime.date.today()

    for code, t in strings.items():
        v = {k: esc(x) for k, x in t.items()}
        v.update(
            html_lang=t['html_lang'], og_locale=t['og_locale'], path=t['path'], url=BASE + t['path'],
            title=esc(t['title']), description=att(t['description']), og_description=att(t['og_description']),
            nav_label=att(t['nav_label']), lang_label=att(t['lang_label']), lang_name=esc(t['name']), lang_short=code.split('-')[0].upper(),
            h1=t['h1'], hreflang=hreflang, year=str(today.year),
            ld_langs=json.dumps(list(strings)), apps_ld=apps_ld(),
            dev_url=f'https://play.google.com/store/apps/developer?id=Rize+Teknoloji&amp;hl={t["play_hl"]}',
            root_script=root_script(strings) if code == 'en' else '',
            langmenu='\n'.join(
                f'    <li><a href="{o["path"]}" hreflang="{c}" lang="{o["html_lang"]}"'
                f'{" aria-current=" + chr(34) + "page" + chr(34) if c == code else ""}>{esc(o["name"])}</a></li>'
                for c, o in strings.items()),
            tiles='\n'.join(tile(a, t, code) for a in APPS),
            waves=waves_svg(),
            news_href='https://wavvytvplus.com/' + SITE_PATHS['tv'].get(code, ''),
            plat=''.join(f'<li>{esc(x)}</li>' for x in ('Android TV', 'Google TV', 'Fire TV', t['phone'], t['tablet'])),
            band=''.join(f'<li>{esc(x)}</li>' for x in BAND * 2),
            shot_tv=shot_url('tv'), set_tv=shot_set('tv'), set_cam=shot_set('cam'), set_player=shot_set('player'), shot_cam=shot_url('cam'), shot_player=shot_url('player'),
            icon_tv=img_url('wavvy-tv-plus.webp'), icon_cam=img_url('wavvy-cam.webp'),
            cta_icons=''.join(f'<img src="{img_url(a[2])}" alt="{att(a[1])}" width="58" height="58" loading="lazy">' for a in APPS),
            guides_href=guides.path(code, strings), guides_label=esc(guides.label(code)),
            tour_title=t['tour_title'], why_title=t['why_title'], cta_title=t['cta_title'],
        )
        v['tour_tabs'], v['tour_shots'], v['tour_caps'] = tour_parts(t, code)
        page = template
        for k, x in v.items():
            page = page.replace('{{' + k + '}}', x)
        if '{{' in page:
            sys.exit(f'{code}: doldurulmamış alan kaldı: {page[page.index("{{"):][:40]}')
        out = os.path.join(ROOT, t['path'].strip('/'), 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as f:
            f.write(page)
        print(f'{code:6} {os.path.relpath(out, ROOT)}')

    links_page()
    guide_paths = guides.build(ROOT, SRC, BASE, strings, APPS, img_url, esc, att)

    urls = []
    for t in strings.values():
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{BASE}{o["path"]}"/>' for c, o in strings.items())
        urls.append(f'  <url><loc>{BASE}{t["path"]}</loc><lastmod>{today.isoformat()}</lastmod>'
                    f'<priority>{"1.0" if t["path"] == "/" else "0.8"}</priority>{alts}</url>')
    alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{BASE}{p}"/>' for c, p in zip(strings, guide_paths))
    urls += [f'  <url><loc>{BASE}{p}</loc><lastmod>{today.isoformat()}</lastmod><priority>0.6</priority>{alts}</url>'
             for p in guide_paths]
    with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                + '\n'.join(urls) + '\n</urlset>\n')
    print('sitemap.xml')


if __name__ == '__main__':
    main()
