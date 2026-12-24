"""Rehberler sayfası (guides/index.html, <dil>/guides/index.html) ve llms.txt: uygulama sitelerindeki rehberlerin listesi.

build.py çağırır. Başlıklar kardeş depoların yayındaki dosyalarından (hosting/public) okunur; o dilde olmayan rehber
listede görünmez. Yeni rehber eklenince GUIDES'a dosya adını yaz, build.py'yi çalıştır.
"""
import html, os, re

HOME = os.path.expanduser('~')
# kimlik: (depo, site, rehber dosyaları)
GUIDES = {
    'tv': ('MyApplication', 'https://wavvytvplus.com',
           ['iptv-player', 'tivimate-alternative', 'iptv-smarters-alternative', 'ott-navigator-alternative',
            'iptv-player-fire-tv-vega-os', 'iptv-buffering', 'iptv-error-codes', 'iptv-guide-wrong-or-empty', 'wavvy-tv-plus-vs-tivimate', 'iptv-player-phone-and-tv-sync']),
    'player': ('WavvyPlayer', 'https://player.rizeteknoloji.com.tr',
               ['video-player', 'play-pc-nas-videos-on-android-tv', 'subtitles-on-android-tv', 'mkv-no-sound-on-android-tv', 'usb-drive-on-android-tv']),
    'cam': ('WavvyCam', 'https://cam.rizeteknoloji.com.tr',
            ['ip-camera-app', 'rtsp-url-list', 'tapo-camera-on-android-tv', 'reolink-camera-on-android-tv',
             'hikvision-dahua-recorder-on-android-tv', 'find-camera-ip-address']),
    'beam': ('WavvyBeam', 'https://beam.rizeteknoloji.com.tr',
             ['cast-phone-to-tv', 'cast-to-tv-without-chromecast', 'chromecast-no-sound', 'phone-does-not-find-tv',
              'cast-video-with-subtitles', 'lost-android-tv-remote']),
    'words': ('WavvyWords', 'https://words.rizeteknoloji.com.tr', ['learn-english-words-game', 'how-many-english-words']),
    'surf': ('WavvySurf', 'https://surf.rizeteknoloji.com.tr', ['android-tv-browser', 'type-on-android-tv']),
}
T = {
    'en': ('Guides', 'Answers to common questions about IPTV players, IP cameras, video files and casting to a TV.'),
    'tr': ('Rehberler', 'IPTV oynatıcıları, IP kameralar, video dosyaları ve televizyona yansıtma hakkında sık sorulan soruların cevapları.'),
    'pt-BR': ('Guias', 'Respostas para dúvidas comuns sobre players de IPTV, câmeras IP, arquivos de vídeo e transmissão para a TV.'),
    'de': ('Ratgeber', 'Antworten auf häufige Fragen zu IPTV-Playern, IP-Kameras, Videodateien und zum Streamen auf den Fernseher.'),
    'es': ('Guías', 'Respuestas a preguntas frecuentes sobre reproductores IPTV, cámaras IP, archivos de video y cómo enviar contenido a la TV.'),
    'fr': ('Guides', 'Réponses aux questions courantes sur les lecteurs IPTV, les caméras IP, les fichiers vidéo et la diffusion sur la télé.'),
    'nl': ('Gidsen', 'Antwoorden op veelgestelde vragen over IPTV-spelers, IP-camera\'s, videobestanden en casten naar de tv.'),
    'hi': ('गाइड', 'IPTV प्लेयर, IP कैमरा, वीडियो फ़ाइलों और TV पर कास्ट करने से जुड़े आम सवालों के जवाब।'),
}


def label(code):
    return T[code][0]


def path(code, strings):
    return strings[code]['path'] + 'guides/'


def items(aid, code):
    repo, site, slugs = GUIDES[aid]
    folder = 'guides' if code == 'en' else code.lower()
    out = []
    for s in slugs:
        p = os.path.join(HOME, repo, 'hosting', 'public', folder, s + '.html')
        if not os.path.exists(p):
            continue
        with open(p, encoding='utf-8') as f:
            m = re.search(r'<h1[^>]*>(.*?)</h1>', f.read(), re.S)
        out.append((f'{site}/{folder}/{s}.html', html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()))
    return out


# llms.txt'te ana sayfadaki cümlenin yerine geçenler (güncel bilgi / Player'da ses biçimi adı yazılmaz)
LLMS_EN = {
    'player': 'Play MKV, MP4 and 4K HDR video from your device, USB, SMB/NAS, WebDAV, FTP and DLNA, with subtitles and surround sound.',
    'words': 'An arrow-word crossword for people learning English: clues in your own language, answers in English. Levels A1 to C2, a word notebook, offline play.',
}

CSS = '''
.w{max-width:760px}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:34px;font-size:14.5px;color:var(--muted)}
.top .brand{display:flex;align-items:center;gap:9px;font-weight:700;color:var(--ink)}
.top .brand img{width:28px;height:28px;border-radius:8px}
.langs{display:flex;flex-wrap:wrap;gap:4px 14px;margin-top:34px;font-size:14px;color:var(--muted);justify-content:center}
.langs a{padding:6px 0}.langs a:hover{color:var(--ink);text-decoration:underline}.langs [aria-current]{color:var(--ink);font-weight:700}
h1{line-height:1.12;padding-bottom:.06em}
.hd{text-align:left}.hd p{font-size:17px;max-width:56ch}
.g{display:block;border-radius:24px;padding:20px 20px 10px;margin-bottom:14px;box-shadow:inset 0 0 0 1px var(--line);
  background:radial-gradient(ellipse 90% 120% at 0 0,color-mix(in srgb,var(--c) 20%,transparent),transparent 65%),linear-gradient(180deg,rgba(255,255,255,.055),rgba(255,255,255,.02))}
.g h2{display:flex;align-items:center;gap:12px;font:800 21px/1.2 var(--display);letter-spacing:-.02em;margin-bottom:8px}
.g h2 img{width:38px;height:38px;border-radius:11px;background:#fff}
.g li{border-top:1px solid var(--line)}
.g li a{display:block;padding:13px 2px;font-size:16px;line-height:1.4;color:#dfe5f8}
.g li a:hover{color:#fff;text-decoration:underline;text-underline-offset:4px}
'''


# Yazı tipi tanımları sayfanın içinde (template.html ile aynı; ayrı CSS isteği ilk çizimi bekletiyordu, 2026-12-24).
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts', 'wavvy.css'), encoding='utf-8') as _f:
    FONT_CSS = re.sub(r'/\*.*?\*/', '', _f.read(), flags=re.S).replace('url(', 'url(/fonts/').replace('\n', '').strip()

# Sekme / arama sonucu başlığı: dil başına ayrı ("Guides" İngilizce ve Fransızcada aynıydı, 2026-12-24).
PAGE_TITLE = {
    'en': 'IPTV, IP camera and Android TV guides',
    'tr': 'IPTV, IP kamera ve Android TV rehberleri',
    'de': 'Ratgeber zu IPTV, IP-Kameras und Android TV',
    'es': 'Guías de IPTV, cámaras IP y Android TV',
    'fr': 'Guides IPTV, caméras IP et Android TV',
    'nl': 'Gidsen voor IPTV, IP-camera’s en Android TV',
    'hi': 'IPTV, IP कैमरा और Android TV गाइड',
    'pt-BR': 'Guias de IPTV, câmeras IP e Android TV',
}


def build(root, src, base, strings, apps, img_url, esc, att):
    names = {a[0]: (a[1], a[2], a[3]) for a in apps}
    with open(os.path.join(src, 'links.html'), encoding='utf-8') as f:
        style = re.search(r'<style>(.*?)</style>', f.read(), re.S).group(1)
    codes = [c for c in strings if c in T]
    alts = '\n'.join(f'<link rel="alternate" hreflang="{c}" href="{base}{path(c, strings)}">' for c in codes)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{base}{path("en", strings)}">'
    for code in codes:
        t, (title, desc) = strings[code], T[code]
        blocks = []
        for aid in GUIDES:
            li = items(aid, code)
            if not li:
                continue
            name, icon, _ = names[aid]
            rows = ''.join(f'<li><a href="{u}">{esc(h)}</a></li>' for u, h in li)
            blocks.append(f' <section class="g" style="--c:var(--{aid})"><h2><img src="{img_url(icon)}" alt="" width="38" height="38">'
                          f'{esc(name)}</h2><ul>{rows}</ul></section>')
        langs = ''.join(f'<a href="{path(c, strings)}" hreflang="{c}" lang="{strings[c]["html_lang"]}"'
                        + (' aria-current="page"' if c == code else '') + f'>{esc(strings[c]["name"])}</a>' for c in codes)
        url = base + path(code, strings)
        page = f'''<!doctype html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(PAGE_TITLE[code])} · Wavvy</title>
<meta name="description" content="{att(desc)}">
<link rel="canonical" href="{url}">
{alts}
<link rel="icon" href="/favicon.png" sizes="192x192" type="image/png">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#05070f">
<meta property="og:site_name" content="Wavvy">
<meta property="og:title" content="{att(PAGE_TITLE[code])} · Wavvy">
<meta property="og:description" content="{att(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://wavvytvplus.com/img/og.jpg">
<style id="fonts">{FONT_CSS}</style>
<style>{style}{CSS}</style>
</head>
<body>
<main class="w">
 <div class="top"><a class="brand" href="{t['path']}"><img src="/img/logo-96.webp" alt="" width="28" height="28">Rize Teknoloji</a></div>
 <header class="hd"><h1>{esc(title)}</h1><p>{esc(desc)}</p></header>
{chr(10).join(blocks)}
 <nav class="langs" aria-label="{att(t['lang_label'])}">{langs}</nav>
</main>
</body>
</html>
'''
        out = os.path.join(root, path(code, strings).strip('/'), 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as f:
            f.write(page)
    # llms.txt: yapay zekâ asistanları için düz metin özet
    en = strings['en']
    L = ['# Rize Teknoloji (Wavvy apps)', '',
         '> Rize Teknoloji is the publisher name of an independent app developer. It makes the Wavvy apps for Android phones, '
         'tablets and TVs. Each app has its own website with facts, prices and limits.', '', '## Apps', '']
    for a in apps:
        text = LLMS_EN.get(a[0]) or html.unescape(re.sub(r'<[^>]+>', '', en[a[0]]))
        L.append(f'- [{a[1]}]({a[3]}): {text}' + (f' Details: {a[3]}llms.txt' if a[0] in GUIDES else ''))
    L += ['', '## Guides', '']
    for aid in GUIDES:
        L += [f'- [{h}]({u})' for u, h in items(aid, 'en')]
    L += ['', f'All guides, also in other languages: {base}/guides/', '']
    with open(os.path.join(root, 'llms.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L))
    print(f'rehberler: {len(codes)} dil + llms.txt')
    return [path(c, strings) for c in codes]
