#!/usr/bin/env python3
"""Generate the Academy hub (index.html here) and each lab's landing page (lab/index.html).
Usage: python3 tools/landing.py /path/to/Claude
"""
import sys, pathlib, html
GH = "https://kayleighatodd-88.github.io/"
HUB = GH + "pediatric-app-academy/"

LABS = [
 dict(code="CICU 01", repo="temporary-pacing-lab", title="Temporary Pacing Lab",
      lede="Temporary epicardial pacing simulator. Pick a mode to begin.",
      card="Epicardial pacing on a 5392-style generator: thresholds, modes, sensing and RAP.",
      modes=[("Teach","teach.html","Guided walkthrough with explanations for instructor-led sessions."),
             ("Practice","practice.html","Hands-on scenarios to build skills at your own pace."),
             ("Check off","checkoff.html","Competency check-off with a summary report.")],
      foot="Texas Center for Pediatric and Congenital Heart Disease · APP education · Educational simulation only"),
 dict(code="CICU 02", repo="cicu-ventilation-lab", title="Ventilation Lab",
      lede="Mechanical ventilation simulator for pediatric cardiac ICU education.",
      card="Mechanical ventilation on a Servo-u–style ventilator with live waveforms and patient physiology.",
      modes=[("Teach","teach.html","Instructor-led teaching with full control of ventilator and patient."),
             ("Learn","learn.html","Ten self-paced modules on the live simulator."),
             ("Check-off","check.html","Blinded APP competency cases with scoring, instructor validation and transcripts.")],
      foot="Independent approximation of a Servo-u–style ventilator for education only. Not a Getinge product or a medical device."),
 dict(code="CICU 03", repo="cicu-waveform-lab", title="Waveform Lab",
      lede="Interpret ECG, arterial line, CVP, SpO₂ and EtCO₂ waveforms on a live bedside monitor. Pick a mode to begin.",
      card="ECG, arterial line, CVP, SpO₂ and EtCO₂ on a live bedside monitor, linked to the Wiggers diagram.",
      modes=[("Teach","teach.html","Instructor-led: 17 CICU scenarios, live physiology controls, teaching points and the Wiggers diagram."),
             ("Learn","learn.html","Nine self-paced modules that walk through each waveform and the cardiac cycle, with practice questions."),
             ("Knowledge Assessment","assess.html","23 case-based multiple-choice questions on a live monitor, with explanations and a topic summary.")],
      foot="Texas Center for Pediatric and Congenital Heart Disease · APP education · Educational simulation only. Independent approximation of a Philips IntelliVue–style monitor; not a Philips product or a medical device."),
 dict(code="CICU 04", repo="cicu-tpn-lab", title="TPN Lab",
      lede="A pediatric cardiac parenteral nutrition simulator: calculate macros and micros, advance TPN day by day, and check your skills. Teach, Learn, then Check-off.",
      card="Pediatric cardiac parenteral nutrition: macros, micros and day-by-day advancement.",
      modes=[("Teach","teach.html","Live calculator sandbox with the math shown, plus worked day-by-day cases and a reference card."),
             ("Learn","learn.html","Ten guided modules (dextrose, protein, lipid and L-carnitine, electrolytes, advancement) with tasks and quizzes."),
             ("Check-off","check.html","Blinded calculations, order-building cases and a knowledge check with a scored report.")],
      foot="Educational simulator — not for patient care. All patients are fictional."),
 dict(code="CICU 05", repo="pediatric-ekg-lab", title="Pediatric EKG Lab",
      lede="Place a pediatric 12-lead from bony landmarks, estimate the QRS axis for age, and recognize PALS and post-op CHD rhythms. Pick a mode to begin.",
      card="12-lead electrode placement, QRS axis by age, and rhythm recognition on a printed-style 12-lead.",
      modes=[("Teach","lab.html#teach","Four worked lessons: reading a tracing, placing the electrodes, finding the axis, and a 26-rhythm library."),
             ("Practice","lab.html#practice","Place all 10 electrodes, estimate the axis on random tracings, and name unknown rhythms, with feedback."),
             ("Knowledge check","lab.html#assess","12 case questions on unlabeled tracings, with explanations and links back to the lessons you missed.")],
      foot="Texas Center for Pediatric and Congenital Heart Disease · APP education · Educational simulation only. Model tracings are schematic and not for clinical interpretation."),
]

# Single-page labs that live in this repo under labs/<folder>/ (no separate landing page).
# The Rounding Simulator's AI coaching, voices and saved history only run inside claude.ai,
# so it is kept here as source and is not listed on the hub (hub=False).
MORE = [
 dict(folder="chest-tube", title="Chest Tube Management Simulator", hub=True,
      card="Chest cut-away with a wet suction, wet seal drainage unit and wall regulator, and Mia, a patient who answers questions: set up, assess, troubleshoot, strip and remove."),
 dict(folder="micro-stewardship", title="Microbiology and Antimicrobial Stewardship Lab", hub=True,
      card="Reading the micro lab, susceptibility reports, choosing an antibiotic, and stewardship cases with a preceptor check-off."),
 dict(folder="immunology", title="Immunology Lab", hub=True,
      card="The immune cells and what they do, innate versus adaptive immunity, and which immune defects lead to which infections."),
 dict(folder="imaging", title="Chest Radiograph and Lines Lab", hub=True,
      card="Read a pediatric chest film in order, find the tip of every tube, line and drain, judge its position and choose the action, then check off."),
 dict(folder="echo", title="Cardiac Echo Imaging", hub=True,
      card="Place, rotate and tilt the probe to find the standard pediatric cardiac views, and see where pericardial fluid collects. Schematic drawings, awaiting clinical review."),
 dict(folder="va-ecmo", title="Pediatric Cardiac VA-ECMO", hub=True,
      card="Trace the circuit, compare cannulation patterns, connect flow to congenital anatomy, and practice recognizing and escalating a change."),
 # Faculty authoring tool, linked from the Radiology Review.
 dict(folder="radiograph-studio", title="Radiograph Studio", hub=False,
      card="Build synthetic pediatric films with editable lines and tubes, then export them for teaching."),
 # Answer key for the Chest Radiograph and Lines Lab cases, so it is for faculty and is not listed.
 dict(folder="radiology-review", title="Pediatric Radiology Review", hub=False,
      card="Nine imaging cases with answers beside published radiographs, for faculty and radiology review."),
 dict(folder="rounding-simulator", title="Rounding Simulator", hub=False,
      card="Pre-round on a patient and present on rounds, with RIME-framed coaching feedback. Runs in claude.ai."),
]

def mark(legs, blip, size=36):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" aria-hidden="true"><path d="M8 42 L24 6 L40 42" fill="none" stroke="{legs}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="M12.5 30 H19.5 L21.75 24 L25 36 L27.25 30 H35.5" fill="none" stroke="{blip}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/></svg>')

def page(title, desc, body, css=None, font=None):
    css, font = css or HUB_CSS, font or HUB_FONT
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="data:image/svg+xml,{mark('%230B1726','%230F6E63').replace('"',"'").replace('<svg ','<svg xmlns=%27http://www.w3.org/2000/svg%27 ')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{font}" rel="stylesheet">
<!-- Generated by pediatric-app-academy/tools/landing.py — edit there, not here. -->
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""

HUB_FONT = "https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap"

HUB_CSS = """/* Academy hub: clean white. Real lab screens, hairline rules, one teal accent. */
:root{--paper:#FFFFFF;--ink:#0B1726;--muted:#52606D;--rule:#E6E9EC;--accent:#0F6E63;--action:#0B1726;--on-action:#FFFFFF;--action-hover:#22344B;
--font:"Instrument Sans","Segoe UI","Helvetica Neue",Arial,sans-serif;--gutter:56px;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--paper:#0C1218;--ink:#EAF0F4;--muted:#9DABB8;--rule:#24303B;--accent:#6FD0BF;--action:#EAF0F4;--on-action:#0C1218;--action-hover:#C9D5DE;color-scheme:dark}}
*{box-sizing:border-box}
html,body{overflow-x:clip}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 var(--font)}
a{color:inherit}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
h1,h2,h3{margin:0;letter-spacing:-.025em;text-wrap:balance;min-width:0}
h1{font-size:clamp(2.375rem,4vw,3.5rem);font-weight:500;line-height:1.08}
h2{font-size:clamp(1.75rem,2.6vw,2.25rem);font-weight:500;line-height:1.15}
h3{font-size:1.1875rem;font-weight:600;line-height:1.3}
p{margin:0;text-wrap:pretty}
img{display:block;width:100%;height:100%;object-fit:cover;object-position:top left}
.wrap{max-width:1360px;margin-inline:auto;padding-inline:var(--gutter)}
header{border-bottom:1px solid var(--rule)}
header .wrap{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px 32px;min-height:72px;padding-block:12px}
.name{font-weight:700;font-size:1.125rem;text-decoration:none}
nav{display:flex;flex-wrap:wrap;gap:28px;font-size:.9375rem}
nav a{text-decoration:none;padding-block:4px}
nav a:hover,h3 a:hover{text-decoration:underline;text-underline-offset:4px}
.hero{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:56px;align-items:center;padding-block:64px}
.lede{font-size:1.1875rem;color:var(--muted);margin-top:22px;max-width:34ch}
.acts{display:flex;flex-wrap:wrap;align-items:center;gap:12px 24px;margin-top:30px}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:6px;background:var(--action);color:var(--on-action);font-weight:600;text-decoration:none}
.btn:hover{background:var(--action-hover)}
.more{color:var(--accent);font-weight:600;text-underline-offset:4px}
.screen{aspect-ratio:1600/900;border:1px solid var(--rule);border-radius:8px;overflow:hidden;box-shadow:0 24px 48px -30px rgba(11,23,38,.4)}
section{scroll-margin-top:16px}
.head{border-top:1px solid var(--ink);padding-top:22px;margin-bottom:32px}
.head p{color:var(--muted);margin-top:6px}
.library{padding-bottom:80px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:48px 32px}
.sys{font-size:.875rem;color:var(--accent);margin:2px 0 0}
.thumb{display:block;aspect-ratio:16/9;border:1px solid var(--rule);border-radius:6px;overflow:hidden;margin-bottom:16px}
.card .desc{color:var(--muted);font-size:.9375rem;margin-top:8px}
.modes{display:flex;flex-wrap:wrap;gap:0 20px;margin-top:6px;font-size:.9375rem;font-weight:600}
.modes a{display:inline-block;padding-block:10px;text-underline-offset:4px}
.soon{display:flex;align-items:center;justify-content:center;aspect-ratio:16/9;border:1px dashed var(--rule);border-radius:6px;margin-bottom:16px;color:var(--muted)}
.paths{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px;padding-bottom:80px}
.paths ol{list-style:none;margin:0;padding:0}
.paths li{border-top:1px solid var(--rule)}
.paths li a,.paths .wait{display:flex;justify-content:space-between;gap:16px;padding:14px 0;text-decoration:none;font-weight:600}
.paths .wait{color:var(--muted)}
.paths li a span,.paths .wait span{color:var(--muted);font-weight:400;text-align:right}
.paths li a:hover{color:var(--accent)}
footer{border-top:1px solid var(--rule);color:var(--muted);font-size:.875rem;padding-block:32px 48px}
footer p{max-width:72ch}
.intro{padding-block:56px 40px}
.intro .sys{margin:0 0 10px}
.intro p.lede{max-width:60ch}
.choices{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px;padding-bottom:80px}
.choice{display:block;border-top:1px solid var(--ink);padding-top:20px;text-decoration:none}
.choice h2{font-size:1.5rem}
.choice p{color:var(--muted);margin-top:8px}
.choice:hover h2{color:var(--accent);text-decoration:underline;text-underline-offset:4px}
@media (max-width:760px){.choices{grid-template-columns:minmax(0,1fr)}}
@media (max-width:1000px){.hero{grid-template-columns:minmax(0,1fr);gap:40px;padding-block:40px}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){:root{--gutter:20px}.grid,.paths{grid-template-columns:minmax(0,1fr)}.paths{gap:56px}nav{gap:20px}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""

# Real screens from each lab, in brand/shots/: (file, width, height, what it shows).
SHOTS = {
 "temporary-pacing-lab": ("pacing", 1600, 815, "Pacing generator set to DDD beside a bedside monitor showing ECG, atrial ECG and arterial line"),
 "cicu-ventilation-lab": ("ventilation", 1600, 922, "Ventilator screen in SIMV with pressure, flow and volume waveforms"),
 "cicu-waveform-lab": ("waveform", 1600, 784, "Learn mode: module list, bedside monitor and the first lesson"),
 "cicu-tpn-lab": ("tpn", 1600, 563, "TPN order for a 3.4 kg infant with calories broken down by source"),
 "pediatric-ekg-lab": ("ekg", 1600, 675, "Lesson on reading a tracing, with rate counted from the boxes between R waves"),
 "echo": ("echo", 1600, 900, "Echo lesson with the probe position and the view it produces"),
 "va-ecmo": ("va-ecmo", 1600, 900, "VA-ECMO circuit diagram lesson"),
 "chest-tube": ("chest-tube", 1600, 900, "Chest tube cut-away with the drainage unit and wall regulator"),
 "imaging": ("imaging", 1600, 900, "Pediatric chest film lesson"),
 "micro-stewardship": ("micro", 1600, 900, "Microbiology lab report lesson"),
 "immunology": ("immunology", 1600, 900, "Immune cells lesson"),
}

def shot(name, w, h, alt, cls, load='loading="lazy"'):
    return f'<div class="{cls}"><img src="brand/shots/{name}.jpg" width="{w}" height="{h}" alt="{html.escape(alt)}" {load}></div>'

# Library order (grouped by body system) and each lab's system. A key is a lab repo or a folder in labs/.
LIBRARY = [("cicu-waveform-lab","Cardiac"),("temporary-pacing-lab","Cardiac"),("pediatric-ekg-lab","Cardiac"),
           ("echo","Cardiac"),("va-ecmo","Cardiac"),
           ("cicu-ventilation-lab","Respiratory"),("chest-tube","Respiratory"),("imaging","Respiratory"),
           ("micro-stewardship","Infectious disease"),("immunology","Allergy and immunology"),
           ("cicu-tpn-lab","GI and nutrition")]
# Suggested order for each path: (lab, index into that lab's modes).
STUDENT_PATH = [("cicu-waveform-lab",1),("pediatric-ekg-lab",0),("cicu-ventilation-lab",1),("cicu-tpn-lab",1)]
PRACTICE_PATH = [("temporary-pacing-lab",2),("cicu-waveform-lab",2),("cicu-ventilation-lab",2),("cicu-tpn-lab",2),("pediatric-ekg-lab",2)]

# Labs without a public link yet: listed on the hub as "Link coming".
COMING = set()

# Labs whose own repo is private: their public copy is served from this repo at labs/<folder>/.
# The private repo stays the source. Copy its lab.html here after each change.
HERE = {"pediatric-ekg-lab": "ekg"}

def base_url(repo):
    return f'{HUB}labs/{HERE[repo]}/' if repo in HERE else f'{GH}{repo}/'

def header():
    return (f'<header><div class="wrap"><a class="name" href="{HUB}">Pediatric APP Academy</a>'
            f'<nav aria-label="Academy"><a href="{HUB}#students">APP students</a><a href="{HUB}#practicing">Practicing APPs</a><a href="{HUB}#library">Library</a></nav></div></header>')

def lab_page(L):
    system = dict(LIBRARY)[L['repo']]
    cards = ''.join(f'<a class="choice" href="{h}"><h2>{html.escape(n)}</h2><p>{html.escape(d)}</p></a>' for n, h, d in L['modes'])
    body = (header() + f'<main class="wrap"><div class="intro"><p class="sys">{system}</p><h1>{html.escape(L["title"])}</h1><p class="lede">{html.escape(L["lede"])}</p></div>'
            + f'<section class="choices" aria-label="Modes">{cards}</section></main>'
            + f'<footer><div class="wrap"><p>{html.escape(L["foot"])}</p><p>Part of the <a href="{HUB}">Pediatric APP Academy</a>. Educational simulation only.</p></div></footer>')
    return page(f'{L["title"]} · Pediatric APP Academy', L['lede'], body)

def hub():
    by = {L['repo']: L for L in LABS}
    cards = ''
    extra = {M['folder']: M for M in MORE}
    for key, system in LIBRARY:
        L = by.get(key) or extra[key]
        if key in COMING:
            cards += (f'<article class="card"><div class="soon">Link coming</div><h3>{html.escape(L["title"])}</h3><p class="sys">{system}</p>'
                      f'<p class="desc">{html.escape(L["card"].replace(chr(8211), "-"))}</p></article>')
            continue
        base = base_url(key) if key in by else f'{HUB}labs/{key}/'
        modes = ''.join(f'<a href="{base}{h}">{html.escape(n)}</a>' for n, h, _ in L['modes']) if key in by else f'<a href="{base}">Open the lab</a>'
        cards += (f'<article class="card"><a href="{base}" tabindex="-1" aria-hidden="true">{shot(*SHOTS[key], "thumb")}</a>'
                  f'<h3><a href="{base}">{html.escape(L["title"])}</a></h3><p class="sys">{system}</p>'
                  f'<p class="desc">{html.escape(L["card"].replace(chr(8211), "-"))}</p><p class="modes">{modes}</p></article>')
    cards += ('<article class="card"><div class="soon">Link coming</div><h3>Rounding Simulator</h3><p class="sys">For everyone</p>'
              '<p class="desc">Pre-round on a patient, present on rounds and get coaching feedback.</p></article>')
    def steps(path):
        return ''.join(f'<li><span class="wait">{html.escape(by[r]["title"])} <span>Link coming</span></span></li>' if r in COMING else
                       f'<li><a href="{base_url(r)}{by[r]["modes"][i][1]}">{html.escape(by[r]["title"])} <span>{html.escape(by[r]["modes"][i][0])}</span></a></li>' for r, i in path)
    body = (header() + '<main>'
      + '<div class="wrap hero"><div><h1>Practice pediatric acute care before the bedside</h1>'
      + '<p class="lede">Simulation and orientation for APP students and practicing APPs.</p>'
      + '<p class="acts"><a class="btn" href="#library">Start a lab</a><a class="more" href="#students">See the student path</a></p></div>'
      + shot(*SHOTS["cicu-waveform-lab"], "screen", 'fetchpriority="high"') + '</div>'
      + '<section class="wrap library" id="library" aria-labelledby="library-h"><div class="head"><h2 id="library-h">Library</h2><p>Every lab, grouped by body system.</p></div>'
      + f'<div class="grid">{cards}</div></section>'
      + '<div class="wrap paths">'
      + '<section id="students" aria-labelledby="students-h"><div class="head"><h2 id="students-h">APP students</h2><p>Build the foundations, in this order.</p></div>' + f'<ol>{steps(STUDENT_PATH)}</ol></section>'
      + '<section id="practicing" aria-labelledby="practicing-h"><div class="head"><h2 id="practicing-h">Practicing APPs</h2><p>Check off what you use at the bedside.</p></div>' + f'<ol>{steps(PRACTICE_PATH)}</ol></section>'
      + '</div></main>'
      + '<footer><div class="wrap"><p>Educational simulations only. Not connected to any medical device and not a substitute for manufacturer instructions, local policy, supervision or clinical judgment.</p></div></footer>')
    return page('Pediatric APP Academy', 'Simulation and orientation for APP students and practicing APPs.', body, HUB_CSS, HUB_FONT)

def main(root):
    R = pathlib.Path(root)
    (R/'pediatric-app-academy'/'index.html').write_text(hub(), encoding='utf-8'); print('hub')
    for L in LABS:
        (R/L['repo']/'index.html').write_text(lab_page(L), encoding='utf-8'); print('landing', L['repo'])
        if L['repo'] in HERE:
            (R/'pediatric-app-academy'/'labs'/HERE[L['repo']]/'index.html').write_text(lab_page(L), encoding='utf-8')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '..')
