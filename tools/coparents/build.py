#!/usr/bin/env python3
"""Builds /voice-recorder-for-co-parents/ (English) and /<lang>/voice-recorder-for-co-parents/
from template.html + tools/coparents/<lang>.json (article text) + tools/i18n/<lang>.json
(store badge/button wording). Run: python3 tools/coparents/build.py"""
import json, os, re, sys
SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(SITE, 'tools'))
from i18n import LANGS, BADGE_OK_FILE  # noqa: E402
HERE = os.path.join(SITE, 'tools', 'coparents')
SLUG = 'voice-recorder-for-co-parents'
BASE = 'https://liferecorderapp.com'
T = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
badge_ok = set(json.load(open(BADGE_OK_FILE)))
ALL = ['en'] + [l for l in LANGS if os.path.exists(os.path.join(HERE, l + '.json'))]

def url(l): return f'{BASE}/{SLUG}/' if l == 'en' else f'{BASE}/{l}/{SLUG}/'

def esc_attr(t): return re.sub(r'<[^>]+>', '', t).replace('"', '&quot;')

def body(d):
    steps = ''.join(f'<div class="step"><b>{i}. {d[f"s{i}_title"]}</b><span>{d[f"s{i}_text"]}</span></div>' for i in (1, 2, 3))
    secs = ''.join(f'<h2>{d[f"h2_{i}"]}</h2><p>{d[f"p{i}"]}</p>' for i in (1, 2, 3, 4))
    faq = ''.join(f'<details><summary>{d[f"q{i}"]}</summary><p>{d[f"a{i}"]}</p></details>' for i in (1, 2, 3, 4))
    return (f'<h1>{d["h1"]}</h1>\n  <p class="intro">{d["intro"]}</p>\n  <p class="fact">{d["fact"]}</p>\n'
            f'  <div class="steps">{steps}</div>\n  {secs}\n  <h2>{d["questions"]}</h2><div class="faq">{faq}</div>')

def build(l):
    d = json.load(open(os.path.join(HERE, l + '.json'), encoding='utf-8'))
    ui = json.load(open(os.path.join(SITE, 'tools', 'i18n', l + '.json'), encoding='utf-8'))
    hl, _, badge, rtl = LANGS.get(l, ('en', '', 'en', False))
    s = T
    s = s.replace('<html lang="en" data-ios="1">', f'<html lang="{hl}" data-ios="1"' + (' dir="rtl">' if rtl else '>'))
    title = f'{d["title"]} — Life Recorder'
    s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{esc_attr(title)}</title>', s)
    s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + esc_attr(d['desc']), s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc_attr(title), s)
    s = s.replace(f'{BASE}/{SLUG}/', url(l))
    alts = ''.join(f'<link rel="alternate" hreflang="{"en" if x == "en" else LANGS[x][0]}" href="{url(x)}">\n' for x in ALL)
    alts += f'<link rel="alternate" hreflang="x-default" href="{url("en")}">\n'
    css = ('[dir=rtl] header a.install{margin-left:0;margin-right:auto}'
           '[dir=rtl] .fact{border-left:0;border-right:3px solid var(--end);border-radius:12px 0 0 12px}') if rtl else ''
    s = s.replace('</style>', css + '</style>', 1).replace('</head>', alts + '</head>', 1)
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": re.sub(r'<[^>]+>', '', d[f'q{i}']),
         "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'<[^>]+>', '', d[f'a{i}'])}} for i in (1, 2, 3, 4)]}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">\n' + json.dumps(faq, ensure_ascii=False) + '\n</script>', s, flags=re.S)
    s = re.sub(r'(<article><div class="wrap">\s*).*?(\n</div></article>)', lambda m: m.group(1) + body(d) + m.group(2), s, flags=re.S)
    s = re.sub(r'(<div class="cta"><div class="wrap">\s*<h2>).*?(</h2>)', lambda m: m.group(1) + d['cta_h2'] + m.group(2), s, flags=re.S)
    s = re.sub(r'(<p class="trust">).*?(</p>)', lambda m: m.group(1) + d['trust'] + m.group(2), s, flags=re.S)
    if l != 'en':
        s = s.replace('usecase_coparents', f'usecase_coparents_{l}')
        s = s.replace(">Install free</a>", f">{ui['install_free']}</a>")
        s = s.replace(">Install free on Google Play</a>", f">{ui['btn_gp']}</a>")
        s = s.replace(">Install free on the App&nbsp;Store</a>", f">{ui['btn_as']}</a>")
        s = s.replace('alt="Get it on Google Play"', f'alt="{esc_attr(ui["gp_alt"])}"')
        s = s.replace('alt="Download on the App Store"', f'alt="{esc_attr(ui["as_alt"])}"')
        if badge in badge_ok:
            s = s.replace('badges/en_badge_web_generic.png', f'badges/{badge}_badge_web_generic.png')
        s = s.replace('src="../assets/download-on-the-app-store.svg"', 'src="/assets/download-on-the-app-store.svg"')
        s = s.replace('<a href="/">Home</a>', f'<a href="/{l}/">{d["home"]}</a>')
        s = s.replace('<a href="/privacy.html">Privacy</a>', f'<a href="/privacy.html">{d["privacy"]}</a>')
        s = s.replace('<a href="/terms.html">Terms</a>', f'<a href="/terms.html">{d["terms"]}</a>')
    out = os.path.join(SITE, SLUG) if l == 'en' else os.path.join(SITE, l, SLUG)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
    return url(l)

if __name__ == '__main__':
    for l in ALL: print(build(l))
