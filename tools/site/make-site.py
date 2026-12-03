"""Builds the three site pages from their sources, with one shared header bar
and footer. Pages link to each other only from the header.

  python3 -I tools/site/make-site.py

Sources:
  site/index.html    archive/1121-download-page/prototypes/t/index.html (download)
  site/demo.html     tools/demo-build/out/index.html, from tools/demo-build/build.py (demo)
  site/about.html    archive/1120-page-trio/prototypes/k/details.html (about)
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = os.path.join(ROOT, 'site')
DL_ROUND = os.path.join(ROOT, 'archive/1121-download-page')

# The standard header bar and footer. The download page builds the same header
# from dl.js; demo and about take it from here.
SHARED_CSS = '''
  /* Shared across the site: header bar, nav boxes, footer */
  .bar { position: sticky; top: 0; z-index: 10; background: #1a672c; box-shadow: 0 2px 8px rgba(20,60,30,.25); }
  .bar .in { width: min(1120px, 100%); margin: 0 auto; padding: .5rem 1.25rem; display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
  .bar .home { display: flex; align-items: center; gap: .6rem; color: #fff; text-decoration: none; font: 700 1.1rem Verdana, Geneva, sans-serif; }
  .bar .home img { width: 36px; height: 36px; }
  .bar nav { display: flex; gap: .35rem; font: 700 .82rem Verdana, Geneva, sans-serif; }
  .bar nav a, .bar nav span { padding: .3rem .85rem; border-radius: 999px; text-decoration: none; }
  .bar nav a { color: #fff; border: 1px solid rgba(255,255,255,.45); }
  .bar nav a:hover { background: rgba(255,255,255,.15); }
  .bar nav span { color: #1a672c; background: #fff; border: 1px solid #fff; }
  @media (max-width: 520px) { .bar .home span { display: none; } .bar nav a, .bar nav span { padding: .25rem .6rem; } }
  footer.sitefoot { margin-top: 3rem; padding-top: 2rem; text-align: center; font-size: .85rem; color: #43524a; }
  footer.sitefoot a { color: inherit; }
  footer.sitefoot .sep { margin: 0 .15rem; } footer.sitefoot .seg { white-space: nowrap; }
'''

PAGES = [('Download', 'download'), ('Demo', 'demo'), ('About', 'about')]

def bar(here, href, icon='icon.png'):
    items = ''.join('<span aria-current="page">%s</span>' % n if n == here else '<a href="%s">%s</a>' % (href[k], n) for n, k in PAGES)
    return ('<header class="bar">\n  <div class="in">\n    <a class="home" href="%s" aria-label="HappyCamper, download page"><img src="%s" alt=""><span>HappyCamper</span></a>\n'
            '    <nav aria-label="HappyCamper pages">%s</nav>\n  </div>\n</header>\n') % (href['download'], icon, items)

DL_SOURCE = os.path.join(DL_ROUND, 'prototypes/t/index.html')
HEART = 'https://github.com/jaymoran103/happycamper-heart'
SEP = ' <span class="sep" aria-hidden="true">•</span> '
FOOTER = ('  <footer class="sitefoot">\n    <div>' + SEP.join([
    '<span class="seg">A free app by <a href="https://github.com/jaymoran103">Jay Moran</a></span>',
    '<a class="seg" href="%s">Source Code</a>' % HEART,
    '<a class="seg" href="%s/releases">All Releases</a>' % HEART,
    '<a class="seg" href="%s/issues/new">Report a problem</a>' % HEART,
]) + '</div>\n  </footer>\n')
ROSTERS = 'https://github.com/jaymoran103/happycamper-heart/releases/latest/download/HappyCamper-demo-data.zip'
CARD_CSS = re.compile(r'^ *(@media [^{]*\{ \.signs |h2\.seealso|\.signs|\.footpills|footer\.sitefoot \.footpills)[^\n]*\n', re.M)
SAMPLES_CSS = '''  footer.sitefoot .sep { margin: 0 .15rem; } footer.sitefoot .seg { white-space: nowrap; }
  .samples { margin: 1.2rem 0 0; display: flex; flex-direction: column; align-items: center; gap: .35rem; text-align: center; }
  .samples a.ros { display: inline-flex; align-items: center; gap: .5rem; padding: .45rem 1rem; border-radius: 8px; border: 1.5px solid var(--blue-edge); background: var(--blue-soft); font-size: .88rem; font-weight: 700; text-decoration: none; }
  .samples a.ros:hover { border-color: var(--blue); }
  .samples span { font-size: .8rem; color: var(--soft); }
'''
CARDS = re.compile(r'    <h2 class="seealso">See also</h2>\n    <nav class="signs"[\s\S]*?    </nav>\n')
# GitHub Pages serves demo.html at /demo, so links leave off the extension.
HREF = {'download': './', 'demo': 'demo', 'about': 'about'}
PAGE_LINK = re.compile(r'"(index|demo|about)\.html"')

def extensionless(h):
    return PAGE_LINK.sub(lambda m: '"%s"' % HREF['download' if m.group(1) == 'index' else m.group(1)], h)

# What message apps show in a link preview. Apps need the image as a full URL.
PREVIEW_IMAGE = 'https://jaymoran103.github.io/happycamper-demo/icon.png'

def preview(title, line):
    return ('<meta name="description" content="%s">\n<meta property="og:title" content="%s">\n'
            '<meta property="og:description" content="%s">\n<meta property="og:image" content="%s">\n') % (line, title, line, PREVIEW_IMAGE)

def sub(text, old, new, count=1):
    assert text.count(old) == count, (text.count(old), old[:70])
    return text.replace(old, new)

PROTO_BAR = re.compile(r'<div class="proto-bar"[\s\S]*?\n</div>\n')

def download():
    h = open(DL_SOURCE, encoding='utf-8').read()
    h = PROTO_BAR.sub('', h, count=1)
    h = sub(h, '</title>\n', '</title>\n' + preview('HappyCamper downloads', 'Installers for Mac, Windows and Linux.'))
    for name in ('site.css', 'g2.css'):
        css = open(os.path.join(DL_ROUND, name), encoding='utf-8').read()
        h = sub(h, '<link rel="stylesheet" href="../../%s">' % name, '<style>\n%s</style>' % css)
    js = open(os.path.join(DL_ROUND, 'dl.js'), encoding='utf-8').read()
    js = sub(js, 'BASE + "../../site/demo.html"', '"demo.html"')
    js = sub(js, 'BASE + "../1120-page-trio/prototypes/k/details.html"', '"about.html"')
    h = sub(h, '<script src="../../dl.js"></script>', '<script>\n%s</script>' % js)
    h = h.replace('../../icon.png', 'icon.png')
    # No page cards. The sample rosters sit with the install steps as their own button.
    h = CARD_CSS.sub('', h)
    h = sub(h, '</style>\n</head>', SAMPLES_CSS + '</style>\n</head>')
    h = CARDS.sub('    <p class="samples"><a class="ros" href="%s"><svg class="csv" viewBox="0 0 70 84" aria-hidden="true"><use href="#i-csv"/></svg>Download demo rosters</a>'
                  '<span>Four sets of sample rosters to demo in the app.</span></p>\n' % ROSTERS, h, count=1)
    h = re.sub(r'    var fp = document[\s\S]*?document\.getElementById\("toAbout"\)\.href = DL\.links\.about;\n', '', h, count=1)
    assert 'toRosters' not in h and 'toDemo' not in h
    h = sub(h, '  <footer data-foot></footer>\n', FOOTER)
    # The footer is static now, so dl.js no longer fills one in.
    h, n = re.subn(r'    var foot = document\.querySelector\("footer\[data-foot\]"\);\n[\s\S]*?\n    }\n', '', h, count=1)
    assert n == 1
    return h

def demo():
    h = open(os.path.join(ROOT, 'tools/demo-build/out/index.html'), encoding='utf-8').read()
    h = re.sub(r'<meta name="description" content="[^"]*">\n', preview('HappyCamper', 'In-browser demo of HappyCamper.'), h, count=1)
    h = sub(h, 'padding: 3rem 1.25rem 2rem; }', 'padding: 0 1.25rem 2rem; }')
    # The download page's hero: logo, name, then one bold green line where it shows the version.
    hero = ('  .sitehead { text-align: center; margin-top: 2rem; }\n  .sitehead img { width: 110px; height: 110px; }\n'
            '  .sitehead h1 { font-size: 2.2rem; line-height: 1.2; margin: .8rem 0 0; }\n'
            '  .sitehead .version { margin: .45rem 0 0; font-size: .95rem; font-weight: 700; color: #2f7340; }\n'
            '  @media (max-width: 820px) { .page { padding-top: 0; } }\n  .intro .headline { margin: 0 0 .75rem; }\n')
    h = sub(h, '</style>', SHARED_CSS + hero + '</style>')
    h = sub(h, '<body>\n<div class="page">\n', '<body>\n' + bar('Demo', HREF) + '<div class="page">\n')
    h = sub(h, '<header class="top">', '<header class="top sitehead">')
    # The headline introduces the overview, so it sits left-aligned above it.
    h = sub(h, '    <p class="headline">Catch schedule problems before your campers do</p>\n  </header>', '    <p class="version">In-browser demo</p>\n  </header>')
    h = sub(h, '    <div class="intro">\n', '    <div class="intro">\n      <h2 class="headline">Catch schedule problems before your campers do</h2>\n')
    h = sub(h, '      <a class="dl" href="https://jaymoran103.github.io/happycamper-heart/docs/">Downloads and sample rosters</a>\n', '')
    h = re.sub(r'  <footer>\n    <div>Created by.*?</footer>\n', FOOTER, h, count=1, flags=re.S)
    return h

def about():
    h = open(os.path.join(ROOT, 'archive/1120-page-trio/prototypes/k/details.html'), encoding='utf-8').read()
    h = PROTO_BAR.sub('', h, count=1)
    h = h.replace('../../../../site/', '').replace('../a/icon.png', 'icon.png')
    h = sub(h, '<title>About HappyCamper</title>\n', '<title>About HappyCamper</title>\n' + preview('About HappyCamper', 'Data, dependencies, and context.'))
    h = CARD_CSS.sub('', h)
    h = CARDS.sub('', h, count=1)
    h = re.sub(r'  <footer class="sitefoot">[\s\S]*?</footer>\n', FOOTER, h, count=1)
    h = sub(h, '  footer.sitefoot a { color: inherit; }\n', '  footer.sitefoot a { color: inherit; }\n  footer.sitefoot .sep { margin: 0 .15rem; } footer.sitefoot .seg { white-space: nowrap; }\n')
    return h

if __name__ == '__main__':
    os.makedirs(SITE, exist_ok=True)
    for name, build in (('index.html', download), ('demo.html', demo), ('about.html', about)):
        open(os.path.join(SITE, name), 'w', encoding='utf-8').write(extensionless(build()))
    for f in ('icon.png', 'whatsnew.json'):
        shutil.copy(os.path.join(DL_ROUND, f), os.path.join(SITE, f))
    print('site/index.html, site/demo.html and site/about.html written')
