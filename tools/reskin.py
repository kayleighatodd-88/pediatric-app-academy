#!/usr/bin/env python3
"""Apply the Pediatric APP Academy theme to the CICU simulator repos.

Idempotent: re-running replaces the previously injected block.
Usage: python3 tools/reskin.py /path/to/Claude   (folder holding the lab repos)
"""
import re, sys, pathlib

HUB = "https://kayleighatodd-88.github.io/pediatric-app-academy/"
FONT_HREF = "https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap"
SANS = '"Instrument Sans", "Segoe UI", "Helvetica Neue", Arial, sans-serif'

# Academy tokens (light, dark) — mirror of the design system's tokens.json
T = {
 'paper': ('#FFFFFF', '#0C1218'), 'surface': ('#FFFFFF', '#141C24'), 'sunken': ('#F4F6F8', '#1B252F'),
 'panel2': ('#F8F9FB', '#1B252F'),
 'ink': ('#0B1726', '#EAF0F4'), 'muted': ('#52606D', '#9DABB8'), 'line': ('#DDE2E7', '#2A3742'),
 'action': ('#0B1726', '#EAF0F4'), 'on-action': ('#FFFFFF', '#0C1218'), 'tint': ('#EEF1F4', '#22303C'),
 'deep': ('#FFFFFF', '#0C1218'), 'deep-ink': ('#0B1726', '#EAF0F4'), 'deep-muted': ('#52606D', '#9DABB8'),
 'hl': ('#0F6E63', '#6FD0BF'), 'hl-deep': ('#0F6E63', '#6FD0BF'), 'on-hl': ('#FFFFFF', '#0C1218'),
 'good': ('#2A7347', '#6FCF97'), 'goodbg': ('#E5F1E9', '#17301F'), 'warn': ('#9A5F00', '#F2B84B'),
 'bad': ('#B3261E', '#FF8A80'), 'badbg': ('#FCEDEB', '#3A1D1A'),
}

# per-lab: old variable -> Academy token (or literal (light, dark))
MAPS = {
 'pacing': {'bg':'paper','panel':'surface','panel2':'panel2','ink':'ink','muted':'muted','line':'line','navy':'ink',
            'orange':'action','on-accent':'on-action','good':'good','amber':'warn','red':'bad','chip':'tint','focus':'action',
            'hdr':'deep','hdr-ink':'deep-ink','hdr-muted':'deep-muted'},
 'waveform': {'bg':'paper','panel':'surface','panel2':'panel2','ink':'ink','muted':'muted','line':'line',
            'orange':'action','on-accent':'on-action','good':'good','goodbg':'goodbg','red':'bad','redbg':'badbg','chip':'tint','focus':'action',
            'hdr':'deep','hdr-ink':'deep-ink','hdr-muted':'deep-muted','w-lv':'ink','w-cursor':'hl-deep','w-axis':'line',
            'w-band1':('rgba(15,110,99,.10)','rgba(111,208,191,.12)')},
 'vent': {'room':'paper','room2':'surface','panel':'surface','panel2':'sunken','ink':'ink','ink2':'muted','line':'line',
            'accent':'action','accent-ink':'on-action','accent-soft':'tint','charcoal':('#0B1726','#0B1726'),'limestone':('#DADFE3','#DADFE3'),
            'shade':('#AEB8C1','#AEB8C1'),'head':'deep','head-ink':'deep-ink'},
 'tpn': {'room':'paper','panel':'surface','panel2':'sunken','ink':'ink','ink2':'muted','line':'line',
            'accent':'action','accent-ink':'on-action','charcoal':('#0B1726','#2A3742'),'shade':('#AEB8C1','#AEB8C1')},
}
MAPS['ekg'] = {k: k for k in T}
FONTVARS = {'ekg':['sans'], 'pacing':['sans'], 'waveform':['sans'], 'vent':['font','serif'], 'tpn':['font','serif','mono']}

def val(v, i): return v[i] if isinstance(v, tuple) else T[v][i]
def decl(lab, i):
    d = ''.join(f'--{k}:{val(v,i)};' for k, v in MAPS[lab].items())
    d += ''.join(f'--{k}:{SANS};' for k in FONTVARS[lab]) if i == 0 else ''
    d += ''.join(f'--paa-{k}:{T[k][i]};' for k in ('deep','deep-ink','deep-muted','hl','hl-deep','on-hl','ink','line','action','on-action'))
    return d

CHROME = """
/* --- Academy chrome --- */
body{font-family:%(sans)s;font-variant-numeric:tabular-nums}
h1,h2,h3,h4{font-family:%(sans)s;letter-spacing:-.01em}
.top,.topbar{background:var(--paa-deep)!important;border-bottom:1px solid var(--paa-line)!important;color:var(--paa-deep-ink)!important}
:is(.top,.topbar) :is(h1,h2,p,span,small,label,a,button,select,b,strong,div){color:var(--paa-deep-ink)!important}
:is(.top,.topbar) :is(a,button,select){background-color:transparent!important;border-color:var(--paa-line)!important}
.top h1,.topbar h1,.brand h1{font-family:%(sans)s!important;font-weight:600}
.paa-home{display:inline-flex;align-items:center;color:var(--paa-deep-ink)!important;border:0;text-decoration:none;padding:4px 16px 4px 0;margin-right:4px;border-right:1px solid var(--paa-line)!important;flex:none;line-height:1.2}
.paa-home b{font-size:15px;font-weight:700}
.paa-home:hover b{text-decoration:underline;text-underline-offset:3px}
.paa-hdr{display:flex;align-items:center;gap:14px;min-width:0}
.toolnav a,.toolnav span,.top nav a,.sibs a{border-radius:6px!important}
.toolnav a:hover,.top nav a:hover{border-color:var(--paa-hl)!important}
:is(.top,.topbar) .toolnav button[aria-current],:is(.top,.topbar) .toolnav button[aria-pressed=true],:is(.top,.topbar) .toolnav button[aria-selected=true],.toolnav span[aria-current],.toolnav a[aria-current],.top nav a[aria-current=page],.toolnav button[aria-current],.toolnav button[aria-pressed=true],.toolnav button[aria-selected=true],.sibs a[aria-current="page"]{background-color:var(--paa-hl)!important;color:var(--paa-on-hl)!important;border-color:var(--paa-hl)!important;opacity:1}
.brand>svg{display:none}
:focus-visible{outline-color:var(--paa-action)}
@media (max-width:640px){.paa-hdr{flex-direction:column!important;align-items:flex-start!important;gap:4px!important}.paa-hdr>*{max-width:100%%!important;min-width:0}.paa-home{padding:0!important;border:0!important}.paa-home b{font-size:13px}}
"""

HOME = f'<!--paa-home--><a class="paa-home" href="{HUB}" aria-label="Pediatric APP Academy home"><b>Pediatric APP Academy</b></a><!--/paa-home-->'

def theme_css(lab, dark_selector_style):
    light, dark = decl(lab, 0), decl(lab, 1)
    if dark_selector_style == 'plain':   # TPN: @media dark { :root{} }
        dk = f'@media (prefers-color-scheme: dark){{:root{{{dark}color-scheme:dark}}}}'
    else:
        dk = (f'@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{{dark}}}}}'
              f':root[data-theme="dark"]{{{dark}}}')
    return f':root{{{light}}}{dk}' + CHROME % {'sans': SANS}

BEGIN, END = '/* PAA-THEME:BEGIN — generated by pediatric-app-academy/tools/reskin.py */', '/* PAA-THEME:END */'

def strip_old(s):
    s = re.sub(re.escape('<style id="paa-theme">') + r'.*?</style>\n?', '', s, flags=re.S)
    s = re.sub(re.escape(BEGIN) + r'.*?' + re.escape(END) + r'\n?', '', s, flags=re.S)
    return re.sub(r'<!--paa-home-->.*?<!--/paa-home-->', '', s, flags=re.S)

def fix_literals(s):
    for old, new in (('#BF5700', '#0F6E63'), ('#A57A00', '#0F6E63'), ('#F8971F', '#6FD0BF'), ('#F2C230', '#6FD0BF'), ('#232A30', '#0B1726')):
        s = re.sub(old, new, s, flags=re.I)
    s = re.sub(r'https://fonts\.googleapis\.com/css2\?family=Atkinson[^"\']+', FONT_HREF, s)
    for old in ('Atkinson Hyperlegible Next', 'Libre Franklin'):
        s = s.replace(old, 'Instrument Sans')
    s = s.replace('The Pediatric APP Academy', 'Pediatric APP Academy')
    return re.sub(r'(<meta name="theme-color" content=")#[0-9A-Fa-f]{6}', r'\g<1>#FFFFFF', s)

def fonts(s, keep_cond=False):
    href = FONT_HREF if not keep_cond else FONT_HREF.replace('&display', '&family=Barlow+Semi+Condensed:wght@400;500;600;700&display')
    return re.sub(r'https://fonts\.googleapis\.com/css2\?family=[^"]+', href, s, count=1)

def html_page(path, lab, wrap=None, keep_cond=False):
    """wrap: (open_old, open_new, close_old, close_new) header edits applied once; HOME goes where '{HOME}' is."""
    s = path.read_text(encoding='utf-8')
    s = strip_old(s); s = fonts(s, keep_cond); s = fix_literals(s)
    s = s.replace('</head>', f'<style id="paa-theme">\n{BEGIN}\n{theme_css(lab, "attr")}\n{END}\n</style>\n</head>', 1)
    if wrap and 'paa-slot' not in s:
        o_old, o_new, c_old, c_new = wrap
        assert o_old in s and c_old in s, (path, 'header markup not found')
        s = s.replace(o_old, o_new, 1).replace(c_old, c_new, 1)
    s = s.replace('<span class="paa-slot"></span>', '<span class="paa-slot"></span>' + HOME, 1)
    assert 'paa-home' in s, (path, 'no home link')
    path.write_text(s, encoding='utf-8'); print('themed', path)

SLOT = '<span class="paa-slot"></span>'

def main(root):
    R = pathlib.Path(root)
    for f in ('teach.html', 'practice.html', 'checkoff.html'):
        html_page(R/'temporary-pacing-lab'/f, 'pacing', ('<header class="top">\n  <div><h1>', '<header class="top">\n  <div class="paa-hdr">' + SLOT + '<div><h1>',
                                                        '</p></div>\n  <nav class="toolnav"', '</p></div></div>\n  <nav class="toolnav"'))
    for f in ('teach.html', 'learn.html', 'check.html'):
        html_page(R/'cicu-ventilation-lab'/f, 'vent', ('<div class="brand">', '<div class="brand paa-hdr">' + SLOT, '<div class="brand">', '<div class="brand">'), keep_cond=True)
    html_page(R/'cicu-waveform-lab'/'src'/'app.html', 'waveform', ('<header class="top">\n  <div>\n    <h1>', '<header class="top">\n  <div class="paa-hdr">' + SLOT + '<div>\n    <h1>',
                                                        'providers</p>\n  </div>', 'providers</p>\n  </div></div>'))
    css = R/'cicu-tpn-lab'/'src'/'style.css'; s = strip_old(css.read_text(encoding='utf-8'))
    s = fix_literals(s).rstrip() + f'\n{BEGIN}\n{theme_css("tpn", "plain")}\n{END}\n'
    css.write_text(s, encoding='utf-8'); print('themed', css)
    sh = R/'cicu-tpn-lab'/'src'/'shell.js'; s = strip_old(sh.read_text(encoding='utf-8'))
    if 'paa-slot' not in s:
        old = '<div class="in"><a class="brand" href="index.html">TPN Lab</a>'
        assert old in s; s = s.replace(old, '<div class="in">' + SLOT + '<a class="brand" href="index.html">TPN Lab</a>', 1)
    s = s.replace(SLOT, SLOT + HOME, 1)
    sh.write_text(fix_literals(s), encoding='utf-8'); print('themed', sh)
    for f in [*(R/'cicu-tpn-lab'/'src').glob('*.js'), R/'cicu-tpn-lab'/'build.py']:
        t = f.read_text(encoding='utf-8'); f.write_text(fix_literals(t), encoding='utf-8')
    ekg(R/'pediatric-ekg-lab'/'lab.html')

def ekg(path):
    """The EKG lab has its own stylesheet, light only: retheme it and swap its mark-and-lockup home link for the name."""
    s = path.read_text(encoding='utf-8')
    s = re.sub(re.escape('<style id="paa-theme">') + r'.*?</style>\n?', '', s, flags=re.S)
    s, n = re.subn(r'(?:<!--paa-home-->)?<a class="paa-home".*?</a>(?:<!--/paa-home-->)?', lambda m: HOME, fix_literals(s), count=1, flags=re.S)
    assert n == 1, (path, 'no home link')
    block = f':root{{{decl("ekg", 0)}}}' + CHROME % {'sans': SANS}
    s = s.replace('</head>', f'<style id="paa-theme">\n{BEGIN}\n{block}\n{END}\n</style>\n</head>', 1)
    path.write_text(s, encoding='utf-8'); print('themed', path)

# Single-page labs under labs/<folder>/ in this repo. Only their stylesheets and masthead change,
# so colours drawn into diagrams and films stay as their authors set them.
LAB_COLORS = {'#232A30': '#0B1726', '#F4F5F6': '#FFFFFF', '#E9ECEE': '#F4F6F8', '#DADFE3': '#DDE2E7', '#5A646C': '#52606D',
              '#F2C230': '#0F6E63', '#A57A00': '#0F6E63', '#0E6B66': '#0F6E63', '#FBF0CC': '#E3F2EF', '#3A3424': '#163B37'}
LAB_CHROME = """
.paa-mast{background:#FFFFFF!important;color:#0B1726!important;border-bottom:1px solid #DDE2E7!important}
.paa-mast :is(a,span,b,div,p,button){color:#0B1726!important}
.paa-home{border-right:1px solid #DDE2E7!important}
.paa-home b{font-size:15px;font-weight:700}
@media (prefers-color-scheme:dark){%s.paa-mast{background:#0C1218!important;border-bottom-color:#2A3742!important}.paa-mast :is(a,span,b,div,p,button){color:#EAF0F4!important}}
"""

def lab_colors(css):
    for old, new in LAB_COLORS.items():
        css = re.sub(old, new, css, flags=re.I)
    return css.replace('Atkinson Hyperlegible Next', 'Instrument Sans').replace('"Atkinson Hyperlegible"', '"Instrument Sans"')

def single_page_labs(labs):
    for path in sorted(labs.glob('*/index.html')):
        s = path.read_text(encoding='utf-8')
        s = re.sub(re.escape('<style id="paa-theme">') + r'.*?</style>\n?', '', s, flags=re.S)
        s = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: m[1] + lab_colors(m[2]) + m[3], s, flags=re.S)
        s = re.sub(r'https://fonts\.googleapis\.com/css2\?family=Atkinson[^"\']+', FONT_HREF, s)
        s = s.replace('The Pediatric APP Academy', 'Pediatric APP Academy')
        s, n = re.subn(r'(?:<!--paa-home-->)?<a class="paa-home".*?</a>(?:<!--/paa-home-->)?', lambda m: HOME, s, count=1, flags=re.S)
        assert n == 1, (path, 'no home link')
        dark = 'prefers-color-scheme' in s
        if 'class="paa-mast"' in s:
            chrome = LAB_CHROME % '' if dark else LAB_CHROME.split('@media')[0]
        else:   # the Rounding Simulator uses the same header and tokens as the standalone simulators
            chrome = theme_css('ekg', 'attr')
        s = s.replace('</head>', f'<style id="paa-theme">\n{BEGIN}\n{chrome}\n{END}\n</style>\n</head>', 1)
        path.write_text(s, encoding='utf-8'); print('themed', path)
    for css in labs.glob('*/*.css'):
        css.write_text(lab_colors(css.read_text(encoding='utf-8')), encoding='utf-8')

if __name__ == '__main__':
    if '--labs' in sys.argv:   # just the labs that live in this repo
        single_page_labs(pathlib.Path(__file__).resolve().parent.parent/'labs')
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else '..')
