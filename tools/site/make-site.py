"""Builds the site from its sources, with one shared header bar and footer.
The home page carries the logo and the pitch, with a card for each page; the
other pages open with a plain title and get straight to their purpose.

  python3 -I tools/site/make-site.py

Sources:
  site/index.html     this file (home)
  site/download.html  archive/1121-download-page/prototypes/t/index.html (download)
  site/demo.html      tools/demo-build/out/index.html, from tools/demo-build/build.py (demo)
  site/about.html     archive/1120-page-trio/prototypes/k/details.html (about)
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = os.path.join(ROOT, 'site')
DL_ROUND = os.path.join(ROOT, 'archive/1121-download-page')

# The standard header bar and footer. The download page builds the same header
# from dl.js; the other pages take it from here. The logo always goes home.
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
    return ('<header class="bar">\n  <div class="in">\n    <a class="home" href="%s" aria-label="HappyCamper home"><img src="%s" alt=""><span>HappyCamper</span></a>\n'
            '    <nav aria-label="HappyCamper pages">%s</nav>\n  </div>\n</header>\n') % (href['home'], icon, items)

DL_SOURCE = os.path.join(DL_ROUND, 'prototypes/t/index.html')
HEART = 'https://github.com/jaymoran103/happycamper-heart'
SEP = ' <span class="sep" aria-hidden="true">•</span> '
FOOTER = ('  <footer class="sitefoot">\n    <div>' + SEP.join([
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
# Pages link by file name while they are built. GitHub Pages serves demo.html
# at /demo, so the written pages leave off the extension.
HREF = {'home': 'index.html', 'download': 'download.html', 'demo': 'demo.html', 'about': 'about.html'}
PAGE_LINK = re.compile(r'"(index|download|demo|about)\.html"')

def extensionless(h):
    return PAGE_LINK.sub(lambda m: '"./"' if m.group(1) == 'index' else '"%s"' % m.group(1), h)

# What message apps show in a link preview. Apps need the image as a full URL.
PREVIEW_IMAGE = 'https://jaymoran103.github.io/happycamper-demo/icon.png'

def preview(title, line):
    return ('<meta name="description" content="%s">\n<meta property="og:title" content="%s">\n'
            '<meta property="og:description" content="%s">\n<meta property="og:image" content="%s">\n') % (line, title, line, PREVIEW_IMAGE)

def sub(text, old, new, count=1):
    assert text.count(old) == count, (text.count(old), old[:70])
    return text.replace(old, new)

PROTO_BAR = re.compile(r'<div class="proto-bar"[\s\S]*?\n</div>\n')

ICON = {
    'down': '<path d="M12,3 V15 M7,10.5 L12,15.5 L17,10.5" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M4,17 V20 H20 V17" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    'globe': '<circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><ellipse cx="12" cy="12" rx="4.5" ry="10" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M2,12 H22 M4,7 H20 M4,17 H20" stroke="currentColor" stroke-width="1.6"/>',
    'shield': '<path d="M12,2 L20,5 V11 Q20,18 12,22 Q4,18 4,11 V5 Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8.5,12 L11,14.5 L15.5,9.5" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
}

HOME_CARDS = [  # page, icon, title, line
    ('download', 'down', 'Download', 'Installers for Mac, Windows, and Linux, plus demo data.'),
    ('demo', 'globe', 'Demo', "In-browser showcase of HappyCamper's core features."),
    ('about', 'shield', 'About', 'How HappyCamper is built, and how data is managed.'),
]

HOME_CSS = '''
  :root { --accent: #1a672c; --accent-dark: #2f7340; --ink: #26302a; --soft: #43524a; --paper: #cfe3c9; }
  *, *::before, *::after { box-sizing: border-box; }
  html { background: var(--paper); }
  body { margin: 0; background: var(--paper); color: var(--ink); font: 16px/1.6 Verdana, Geneva, sans-serif; }
  a { color: var(--accent-dark); }
  .page { width: min(64rem, 100%); margin: 0 auto; padding: 0 1.25rem 3rem; box-sizing: border-box; }
  .splash { text-align: center; margin-top: 3rem; }
  .splash img { width: 128px; height: 128px; }
  .splash h1 { margin: .8rem 0 0; font-size: 2.4rem; line-height: 1.2; }
  .splash .sell { margin: .6rem 0 0; font-size: 1.15rem; font-weight: 700; color: var(--accent-dark); }
  .splash p { margin: .7rem 0 0; color: var(--soft); text-align: left; }
  .splash .sell { text-align: left; }
  .cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: .8rem; margin: 2.5rem 0 0; }
  .cards a { display: flex; flex-direction: column; align-items: center; gap: .35rem; padding: 1.2rem 1rem 1.1rem; border-radius: 12px; text-align: center; text-decoration: none; color: var(--ink); background: #e6f1e2; border: 1.5px solid #a3c49b; }
  .cards a:hover { border-color: #1a672c; }
  .cards svg { width: 30px; height: 30px; color: #1a672c; }
  .cards a div { display: flex; flex-direction: column; gap: .2rem; }
  .cards b { font-size: 1rem; }
  .cards span { font-size: .82rem; line-height: 1.45; color: var(--soft); }
  @media (max-width: 600px) { .cards { grid-template-columns: 1fr; } .cards a { flex-direction: row; gap: .9rem; text-align: left; } }
  footer.sitefoot { margin-top: 3rem; padding-top: 2rem; text-align: center; font-size: .85rem; color: var(--soft); }
'''

# One plain title per page, in the place the logo and name used to be.
TITLE_CSS = '  .pagetitle { margin: 2.25rem 0 0; font-size: 1.9rem; line-height: 1.2; }\n'

def home():
    cards = ''.join('      <a href="%s"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg><div><b>%s</b><span>%s</span></div></a>\n'
                    % (HREF[k], ICON[ic], title, line) for k, ic, title, line in HOME_CARDS)
    return ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>HappyCamper</title>\n'
            + preview('HappyCamper', 'Catch schedule problems before your campers do.') +
            '<link rel="icon" href="icon.png">\n<style>' + SHARED_CSS + HOME_CSS + '</style>\n</head>\n<body>\n'
            + bar('', HREF) +
            '<div class="page">\n  <main>\n    <div class="splash">\n'
            '      <img src="icon.png" alt="">\n      <h1>HappyCamper</h1>\n'
            '      <p class="sell">Catch schedule problems before your campers do</p>\n'
            '      <p>HappyCamper validates camp rosters against each other, highlighting gaps like missing assignments, aquatic mismatches, and poor preference satisfaction.</p>\n'
            '      <p>Filters make it easy to isolate each problem, and presets save your most helpful views. The app stays true to the spreadsheet data that informs it, with straightforward exports for easy handoffs to your team and main platform.</p>\n'
            '    </div>\n    <nav class="cards" aria-label="HappyCamper pages">\n' + cards + '    </nav>\n  </main>\n'
            + FOOTER + '</div>\n</body>\n</html>\n')


def download():
    h = open(DL_SOURCE, encoding='utf-8').read()
    h = PROTO_BAR.sub('', h, count=1)
    h = sub(h, '</title>\n', '</title>\n' + preview('HappyCamper downloads', 'Installers for Mac, Windows and Linux.'))
    for name in ('site.css', 'g2.css'):
        css = open(os.path.join(DL_ROUND, name), encoding='utf-8').read()
        h = sub(h, '<link rel="stylesheet" href="../../%s">' % name, '<style>\n%s</style>' % css)
    js = open(os.path.join(DL_ROUND, 'dl.js'), encoding='utf-8').read()
    js = sub(js, 'download: "index.html"', 'download: "download.html"')
    js = sub(js, 'href="index.html" aria-label="HappyCamper, download page"', 'href="index.html" aria-label="HappyCamper home"')
    js = sub(js, 'BASE + "../../site/demo.html"', '"demo.html"')
    js = sub(js, 'BASE + "../1120-page-trio/prototypes/k/details.html"', '"about.html"')
    h = sub(h, '<script src="../../dl.js"></script>', '<script>\n%s</script>' % js)
    h = h.replace('../../icon.png', 'icon.png')
    # The home page has the logo and name, so this page opens with its purpose.
    h = sub(h, '      <img src="icon.png" alt="HappyCamper logo">\n      <h1>HappyCamper</h1>\n', '      <h1>Download</h1>\n')
    h = sub(h, '.hero h1 { margin: .8rem 0 0; font-size: 2.2rem; line-height: 1.2; }', '.hero h1 { margin: 0; font-size: 1.9rem; line-height: 1.2; }')
    h = sub(h, '.hero { text-align: center; margin-top: 2rem; }', '.hero { text-align: center; margin-top: 2.25rem; }')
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
    h = sub(h, '</style>', SHARED_CSS + TITLE_CSS + '  @media (max-width: 820px) { .page { padding-top: 0; } }\n</style>')
    h = sub(h, '<body>\n<div class="page">\n', '<body>\n' + bar('Demo', HREF) + '<div class="page">\n')
    # The pitch lives on the home page, so the demo opens on the demo itself.
    h, n = re.subn(r'  <header class="top">[\s\S]*?</header>\n', '  <h1 class="pagetitle">In-browser demo</h1>\n', h, count=1)
    assert n == 1
    h, n = re.subn(r'    <div class="intro">\n[\s\S]*?    </div>\n', '', h, count=1)
    assert n == 1
    h = re.sub(r'  <footer>\n    <div>Created by.*?</footer>\n', FOOTER, h, count=1, flags=re.S)
    return h

ABOUT_SECTIONS = '''    <section>
      <h2>How data is used</h2>
      <p>HappyCamper works entirely with CSV files, so it's as flexible as the rosters you give it. Rosters come in as spreadsheets and go back out the same way, and everything in between stays a table you can read at a glance.</p>
      <p>Once downloaded, the app will never need to touch the internet. All file imports and exports are manual, and the app holds no data between runs. It can save presets like view configurations, but no real roster content can persist.</p>
      <p>By never holding data after a session ends, HappyCamper avoids confusion as a duplicate data source for your team, and everything you see is based on the newest given input.</p>
    </section>

    <section>
      <h2>Built to outlast its developer</h2>
      <p>HappyCamper is future-proof wherever possible, requiring minimal support down the road. Because it never touches the internet, there's no server to maintain or account system to manage. Any fancier solution risks ending up as one more computer headache for a team whose productive time is better spent outside.</p>
      <p>Java is a widely supported language, great for building extensible apps that can run on almost any computer, and the downloads page offers versions for Windows, Mac, and Linux.</p>
      <p>The core features and filters all share a simple structure that stays true to the CSV format it works with, making it easy to add and toggle new features. Throughout summer 2026, user feedback was quickly implemented and delivered with no big reworks or tradeoffs to manage.</p>
      <p>The biggest potential breaking point is the data it receives. The current implementation is adapted for a specific camp's input format, verified to work on schedules generated by their main camp app between 2024 and 2026.</p>
      <p>The app's code is public and free, making it easy for anyone to review, copy, and modify for new camps and new needs. If you're interested in doing so, I'd love to support: reach out to <a href="mailto:jaymorandev@gmail.com">jaymorandev@gmail.com</a> with any questions or ideas!</p>
    </section>

    <section>
      <h2>How I built it</h2>
      <p>I wrote and tested the original app entirely by hand. Since spring 2025, I've used agentic coding tools to improve test coverage and revise more efficiently, but every change is still thoroughly reviewed. Real camper data has never touched those tools or a public repo; everything used for testing and demos is anonymized or fabricated.</p>
      <p>I take pride in HappyCamper's internal logic, its extensible design, and the human effort behind it.</p>
    </section>

'''

FUTURE_WORK = '''      <ul>
        <li><b>Help and tutorials:</b> The in-app help screens haven't seen much attention since the handwritten version from early 2025. New features are still used primarily by the people who conceived of them, so updating these buttons has stayed low priority until now.</li>
        <li><b>Visual polish:</b> Built from scratch with tools that have existed for 30 years, the program looks 30 years old. Users have consistently ranked a modern UI below the features they requested, and the clear, sturdy layouts have held up so far.</li>
        <li><b>Browser edition:</b> I'm considering a lighter, browser-based implementation of this tool. As a serverless static site with a downloadable HTML counterpart, it would be even easier to access without compromising on privacy or reliability.</li>
      </ul>
'''

def about():
    h = open(os.path.join(ROOT, 'archive/1120-page-trio/prototypes/k/details.html'), encoding='utf-8').read()
    h = PROTO_BAR.sub('', h, count=1)
    h = h.replace('../../../../site/', '').replace('../a/icon.png', 'icon.png')
    h = sub(h, '<a href="index.html">Download</a>', '<a href="download.html">Download</a>')
    h = sub(h, 'aria-label="HappyCamper, download page"', 'aria-label="HappyCamper home"')
    h = sub(h, '      <h1>About HappyCamper</h1>\n', '      <h1>About</h1>\n')
    # The home page makes the pitch, so About opens on what the app does with your data.
    for pattern, text in (
        (r'<p>HappyCamper is a standalone desktop app[^<]*</p>',
         '<p>HappyCamper is a desktop app that runs entirely on your computer, comparing camp rosters to catch common errors.</p>'),
        (r'<h2>What it does</h2>', '<h2>How it works</h2>'),
        (r"<p>HappyCamper's core utility[^<]*</p>",
         '<p>HappyCamper is a small Java app that installs like any other program on your computer.</p>\n'
         '      <p>The core utility is to simply cross check the two given rosters, flagging missed assignments or data gaps. A set of supplemental filters makes it easy to check for a wider set of potential issues, like aquatic assignments that contradict camper swim levels, or campers with poor preference satisfaction.</p>'),
        (r'      <p>Additional features offer more advanced analysis[^<]*</p>\n', ''),
        (r'<p class="figcap">[^<]*</p>',
         '<p class="figcap">Two rosters come from an external source, to be merged and reviewed within HappyCamper. Straightforward exports make it easy to hand data back to any other platform.</p>'),
        (r'<p>HappyCamper was built to outlast its developer\.[^<]*</p>',
         "<p>HappyCamper's features and filters share one simple design, so adding a new check is a small change, not a rework. "
         'Throughout the 2026 season, new features went in quickly as camp needs came up, and the app can keep adapting the same way.</p>'),
        (r'      <p>HappyCamper is not meant to replace[^<]*</p>\n', ''),
    ):
        h, n = re.subn(pattern, lambda m, t=text: t, h, count=1)
        assert n == 1, pattern
    # The sections between How it works and History: how data is used, why it lasts, and how it was built.
    a = h.index('    <section>\n      <h2>Future-proof</h2>')
    b = h.index('    <section>\n      <h2>History</h2>')
    h = h[:a] + ABOUT_SECTIONS + h[b:]
    a = h.index('      <h3>Future Work</h3>\n') + len('      <h3>Future Work</h3>\n')
    b = h.index('      </ul>\n', a) + len('      </ul>\n')
    h = h[:a] + FUTURE_WORK + h[b:]
    h = sub(h, '<title>About HappyCamper</title>\n', '<title>About HappyCamper</title>\n' + preview('About HappyCamper', 'Data, dependencies, and context.'))
    h = CARD_CSS.sub('', h)
    h = CARDS.sub('', h, count=1)
    h = re.sub(r'  <footer class="sitefoot">[\s\S]*?</footer>\n', FOOTER, h, count=1)
    h = sub(h, '  footer.sitefoot a { color: inherit; }\n', '  footer.sitefoot a { color: inherit; }\n  footer.sitefoot .sep { margin: 0 .15rem; } footer.sitefoot .seg { white-space: nowrap; }\n')
    return h

if __name__ == '__main__':
    os.makedirs(SITE, exist_ok=True)
    for name, build in (('index.html', home), ('download.html', download), ('demo.html', demo), ('about.html', about)):
        open(os.path.join(SITE, name), 'w', encoding='utf-8').write(extensionless(build()))
    for f in ('icon.png', 'whatsnew.json'):
        shutil.copy(os.path.join(DL_ROUND, f), os.path.join(SITE, f))
    print('site/index.html, download.html, demo.html and about.html written')
