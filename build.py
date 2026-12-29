"""Edit the words here, then run: python3 build.py
Writes one HTML file per page to site/, and the same pages in one file to preview/."""
import re, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent; NAME = 'AIRTRIX Aerospace and Defence Technologies LLP'; MAIL = 'aegisisdefenceandaerospace@gmail.com'
PIC = dict(bird='Dark mechanical bird-like aircraft with feathered wings on a workbench', male='Grey unmanned aircraft with long wings and a V-shaped tail above the clouds', sky='Dark blended-wing unmanned aircraft in front of mountains at dusk', lab='Wing framework held in a test rig in a workshop, with screens behind it')
def img(n, cls='', eager=False): return f'<img{f" class={cls}" if cls else ""} src="img/{n}.jpg" width="1440" height="810" alt="{PIC[n]}"{"" if eager else " loading=lazy"}>'
def btn(to, t, alt=False): return f'<a class="btn{" alt" if alt else ""}" href="@{to}">{t}</a>'
def go(to, t): return f'<a class="go" href="@{to}">{t}</a>'
def eye(t): return f'<p class="eye">{t}</p>'
def band(x, alt=False, id=''): return f'<section class="band{" alt" if alt else ""}"{f" id={id}" if id else ""}><div class="wrap">{x}</div></section>\n'
def head(e, h, link=''): return f'<div class="top"><div class="stack">{eye(e)}<h2>{h}</h2></div>{link}</div>'
def split(l, r, mid=False): return f'<div class="split{" mid" if mid else ""}"><div class="stack">{l}</div>{r}</div>'
def page(n, e, h, p): return f'<section class="hero page">{img(n, eager=True)}<div class="wrap"><div class="stack">{eye(e)}<h1>{h}</h1><p class="lead">{p}</p></div></div></section>\n'
def panel(e, t): return f'<div class="panel"><p class="mono">{e}</p><p class="say">{t}</p></div>'

# key: (picture, programme, status, name, short text, long text). An empty picture shows the name in Hindi.
PROG = dict(
 baaz=('bird', 'Programme 01', 'In development', 'Baaz: Biomimetic Bird UAV', 'Exploring the intersection of nature and aerospace engineering, our Biomimetic Bird UAV programme investigates how principles of natural flight can shape unmanned aircraft.', 'Baaz is named after the falcon. The programme studies how birds fly, and what their wings can teach us about building an unmanned aircraft.'),
 male=('male', 'Programme 02', 'R&amp;D', 'MALE UAV Concept', 'A concept study for a medium-altitude, long-endurance (MALE) unmanned aircraft.', 'MALE stands for medium altitude, long endurance: aircraft that stay in the air for long periods to watch over a wide area. This is a concept study.'),
 shaurya=('', 'Programme 03', 'In development', 'Shaurya', 'An air-launched unmanned strike drone.', 'An air-launched unmanned strike drone. Its name means bravery.'))
visual = lambda p: img(p) if p else '<div class="name" lang="hi" role="img" aria-label="Shaurya, written in Hindi">शौर्य</div>'
card = lambda k: (lambda p, a, b, n, s, l: f'<a class="card" href="@projects#{k}">{visual(p)}<div class="in"><p class="mono meta"><span>{a}</span><b>{b}</b></p><h3>{n}</h3><p>{s}</p></div></a>')(*PROG[k])
def programme(k, i):
    p, a, b, n, s, l = PROG[k]; pic = (img(p, 'shot') if p else '<div class="name shot" lang="hi" role="img" aria-label="Shaurya, written in Hindi">शौर्य</div>')
    return band(split(f'{eye(a+" · "+b)}<h2>{n}</h2><p class="lead">{l}</p><p>Details are shared on request.</p>{go("contact", "Contact to access")}', f'<figure>{pic}</figure>', True), i % 2 == 1, k)
# To use a photo, put the file in site/img and write its name (such as arnav.jpg) in the last '' of the line.
PEOPLE = [('AP', 'Arnav Naval Pal', 'Co-Founder &amp; CEO', 'Arnav holds a Commercial Pilot Licence (CPL) and is a practising pilot.', ''), ('RK', 'Rahul Sunil Kumar', 'Co-Founder &amp; CTO', 'Rahul is a mechanical engineering graduate.', ''),
 ('TA', 'Tia Aggarwal', 'Senior Partner, Business &amp; Company Operations', 'Tia is a law graduate from Gujarat National Law University.', ''), ('AD', 'Apurva Dhanpat', 'Senior Partner, Research &amp; Development', 'Apurva is a mechanical engineering graduate.', '')]
people = lambda ps: '<div class="cards two">' + ''.join(f'<article class="card"><div class="face"{"" if f else " aria-hidden=true"}>{f"<img src=img/{f} alt={chr(34)}{n}{chr(34)}>" if f else i}</div><div class="in"><p class="mono">{r}</p><h3>{n}</h3><p>{b}</p></div></article>' for i, n, r, b, f in ps) + '</div>'
FORM = '''<!-- Netlify Forms: turn on form detection in Netlify, then deploy again. -->
<form id="partner-form" name="partner" action="/" method="POST" data-netlify="true" netlify-honeypot="_gotcha"><input type="hidden" name="form-name" value="partner"><input type="text" name="_gotcha" tabindex="-1" autocomplete="off" hidden>
<label for="name">Name<input id="name" name="name" autocomplete="name" required></label><label for="organisation">Organisation (optional)<input id="organisation" name="organisation" autocomplete="organization"></label>
<label class="full" for="email">Email<input id="email" name="email" type="email" autocomplete="email" required></label><label class="full" for="message">Message<textarea id="message" name="message" required></textarea></label>
<p class="note full">Please do not send classified or sensitive information through this form.</p><div class="full"><button class="btn" type="submit">Send message</button></div><p class="form-status full" role="status"></p></form>'''

P = {}
P['home'] = (NAME, 'AIRTRIX is an Indian aerospace and defence technology company developing next-generation unmanned systems.',
 f'<section class="hero">{img("sky", eager=True)}<div class="wrap"><div class="stack">{eye("AIRTRIX · India")}<h1>Engineering the future of autonomous aviation.</h1><p class="lead">Indigenous innovation. Biomimetic flight. Advanced unmanned aerospace systems.</p><div class="acts">{btn("vision", "Discover our vision")}{btn("projects", "Explore our programmes", True)}</div></div><a class="card feature" href="@projects#male">{img("male", eager=True)}<div class="in"><div><p class="mono">Programme 02 · R&amp;D</p><h3>MALE UAV Concept</h3></div><span class="arrow" aria-hidden="true"></span></div></a></div></section>\n'
 + band(split(f'{eye("Institutional overview")}<h2>Building indigenous aerospace capabilities.</h2>', f'<div class="stack"><p class="lead">AIRTRIX is an Indian aerospace and defence technology company dedicated to researching and developing advanced unmanned systems for air, ground and sea. Our work is driven by engineering curiosity, indigenous innovation and a long-term commitment to strengthening India’s aerospace and defence capabilities.</p><p>By Indians, for Indians, created by Indians.</p>{go("team", "Read about us")}</div>'), True)
 + band(head('Core technology programmes', 'Our programmes', go('projects', 'All programme details')) + '<div class="cards">' + ''.join(map(card, PROG)) + '</div>')
 + band(split(f'{eye("Engineering philosophy")}<h2>Inspired by nature. Driven by engineering.</h2><p class="lead">Our research philosophy bridges biological flight efficiency with disciplined aerospace systems engineering. By studying natural aerodynamics alongside modern autonomous flight architectures, AIRTRIX works to establish sovereign capabilities in unmanned aviation from first principles.</p>{btn("opportunity", "Why we build", True)}', f'<figure>{img("lab", "shot")}</figure>', True), True)
 + band(head('Purpose &amp; direction', 'An indigenous future in aerospace.') + '<div class="cards two">' + panel('Vision', 'To become India’s next big aerospace company.') + panel('Purpose', 'To help India keep a technological advantage, through indigenous research, advanced engineering and next-generation unmanned systems.') + '</div>', id='vision')
 + band(split(f'{eye("Our founders")}<h2>Founded by a pilot and an engineer.</h2>', f'<div class="stack"><p class="lead">AIRTRIX was founded in Vadodara, Gujarat, in November 2026 by Arnav Naval Pal, a practising pilot, and Rahul Sunil Kumar, a mechanical engineering graduate.</p><p>They bring together experience from the cockpit and training in engineering, with a shared goal: next-generation defence technology made in India, for India.</p>{go("team", "Meet the team")}</div>'), True)
 + band(split(f'{eye("Contact")}<h2>Partner with us.</h2><p class="lead">We would like to hear from the armed forces, industry, investors and research institutions.</p>', FORM), id='contact'))
P['team'] = ('Team', 'Meet the co-founders and senior partners of AIRTRIX.', page('lab', 'Leadership', 'Our team.', 'Aviation, engineering, law and research, working on one goal.')
 + band(head('Leadership', 'Co-founders') + people(PEOPLE[:2])) + band(head('Leadership', 'Senior partners') + people(PEOPLE[2:]), True))
P['projects'] = ('Projects', 'The unmanned aircraft programmes at AIRTRIX.', page('sky', 'Core technology programmes', 'Our programmes.', 'Three unmanned programmes, from research to development.')
 + ''.join(programme(k, i) for i, k in enumerate(PROG)) + '<section class="band alt" style="padding-block:32px"><div class="wrap"><p class="note">The aircraft pictures on this site are concept illustrations. They do not show finished AIRTRIX products.</p></div></section>\n')
P['roadmap'] = ('Grants &amp; Roadmap', 'Grants and the future roadmap of AIRTRIX.', page('male', 'Growth', 'Grants &amp; Roadmap.', 'How we plan to grow, from our founding to our long-term vision.')
 + band(head('Direction', 'Roadmap') + '<ol class="route"><li class="done"><p class="mono">November 2026</p><h3>AIRTRIX is founded</h3><p>The company begins in Vadodara, Gujarat.</p></li><!-- TO ADD A MILESTONE: copy one <li> block and change its words --><li><p class="mono">Long term</p><h3>Our vision</h3><p>To become India’s next big aerospace company.</p></li></ol>')
 + band(split(f'{eye("Funding")}<h2>Grants</h2>', '<p class="lead">Grant details will be published here once they are confirmed.</p>'), True))
P['opportunity'] = ('The Opportunity', 'Why India needs self-reliance in defence technology now.', page('bird', 'The opportunity', 'Why India should build its own.', 'Why India should build its own next-generation defence technology.')
 + band(split(f'{eye("The problem")}<h2>The problem we are solving.</h2>', '<div class="stack"><p class="lead" style="color:#fff">India’s armed forces need modern unmanned systems that are designed and built at home.</p><p>Relying on imported technology can leave a country dependent on others for supply, support and upgrades. AIRTRIX wants to give India more capability of its own.</p></div>'))
 + band(head('Why now, why India', 'Two reasons to start now') + '<div class="cards two">' + ''.join(f'<div class="panel"><h3>{a}</h3><p>{b}</p></div>' for a, b in [('Self-reliance in defence technology', 'Systems designed in India can be shaped around the needs of India’s own forces, and improved here as those needs change.'), ('Less dependence on imports', 'Building at home keeps knowledge, skills and control of critical technology within the country.')]) + f'</div><div class="acts" style="margin-top:40px">{btn("contact", "Partner with us")}</div>', True))

NAV = [('home', 'Home'), ('team', 'Team'), ('projects', 'Projects'), ('roadmap', 'Grants &amp; Roadmap'), ('opportunity', 'The Opportunity')]
LOGO = '<a class="logo" href="@home"><img src="mark.svg" width="38" height="36" alt="">AIRTRIX</a>'
FOOT = f'<footer><div class="wrap"><div class="foot"><div class="stack" style="gap:16px">{LOGO}<p>{NAME}</p><p>By Indians, for Indians, created by Indians.</p></div><div><h2>Pages</h2><ul>{"".join(f"<li><a href={chr(34)}@{i}{chr(34)}>{t}</a></li>" for i, t in NAV)}</ul></div><div><h2>Contact</h2><dl><div><dt>Email</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div><div><dt>Phone</dt><dd><a href="tel:+918522812340">+91 85228 12340</a></dd></div><div><dt>Address</dt><dd>301, Rajshree Center, near Kala Ghoda Circle, Sayajiganj, Vadodara, Gujarat 390005, India</dd></div></dl></div></div><p class="legal">© 2026 {NAME}. All rights reserved.</p></div></footer>'
def doc(title, desc, mains, cur, extra=''):
    items = ''.join(f'<li><a href="@{i}"{" aria-current=page" if i == cur else ""}>{t}</a></li>' for i, t in NAV)
    return f'''<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><title>{title}</title>{extra}
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{desc}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta name="theme-color" content="#0f1217">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css"></head><body>
<a class="skip" href="#main">Skip to content</a>
<header><div class="wrap">{LOGO}<button id="menu" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 5h18M3 12h18M3 19h18"/></svg></button><nav id="nav" aria-label="Main"><ul>{items}<li><a class="btn" href="@contact">Partner with us</a></li></ul></nav></div></header>
{mains}
{FOOT}
<script src="main.js"></script></body></html>
'''
def link(h, one):
    def f(m):
        a, b = m[1], m[2]
        if one: return f'href="#{b or a}"'
        return f'href="{"index.html#"+a if a in ("contact", "vision") else ("index" if a == "home" else a)+".html"+("#"+b if b else "")}"'
    return re.sub(r'href="@(\w+)(?:#(\w+))?"', f, h)
site, prev = ROOT/'site', ROOT/'preview'
for i, (t, d, h) in P.items(): (site/('index.html' if i == 'home' else i+'.html')).write_text(link(doc(t if i == 'home' else t+' | AIRTRIX', d, f'<main id="main">{h}</main>', i), False))
shutil.rmtree(prev, ignore_errors=True); prev.mkdir()
for x in ('style.css', 'main.js', 'mark.svg', 'favicon.svg'): shutil.copy(site/x, prev/x)
for x in ('img', 'fonts'): shutil.copytree(site/x, prev/x)
s = '\n<meta name="claude:search" content="Website for AIRTRIX, an Indian aerospace and defence company developing unmanned aircraft. Visitors browse home, team, projects, grants and roadmap, and opportunity pages, with a contact form. Dark slate and steel blue, with 3D aircraft pictures.">'
mains = '\n'.join(f'<main data-page="{i}"{" id=main" if i == "home" else " hidden"}>{h}</main>' for i, (t, d, h) in P.items())
(prev/'index.html').write_text(link(doc('AIRTRIX website, slate design', P['home'][1], mains, 'home', s), True)); print('built')
