#!/usr/bin/env python3
"""Static site builder for victoriavonberg.com — shared header/footer, main pages plus one page per service."""
import hashlib, html as htmllib, json, pathlib, re, sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "out")
OUT.mkdir(parents=True, exist_ok=True)

# Clean addresses: files are still written as services.html, but every link points to /services,
# which GitHub Pages serves from that file. Pass --html-links to keep .html links, for viewing a copy
# on a server that can't do this.
CLEAN = "--html-links" not in sys.argv


# Changes whenever the site does, so browsers never mix new pages with an old cached style.css or main.js
HERE = pathlib.Path(__file__).resolve().parent
VERSION = hashlib.sha1((HERE / "build.py").read_bytes() + (HERE / "style.css").read_bytes()).hexdigest()[:8]


def url(file):
    """Public path of a page: services.html -> /services, index.html -> /"""
    return "/" if file == "index.html" else "/" + file.removesuffix(".html")


SITE = "Victoria von Berg"
PHONE = "(917) 536-3710"
TEL = "+19175363710"
EMAIL = "care@victoriavonberg.com"
ADDR1 = "276 Fifth Avenue, Suite 604"
ADDR2 = "New York, NY 10001"
# Opens the visitor's texting app with the request already written.
SMS = f"sms:{TEL}?&amp;body=Hi%2C%20please%20send%20me%20an%20Ivy%20Pay%20link.%20My%20name%20is%20"
# Google Apps Script web app that emails contact-form inquiries (code in form/). Ends in /exec.
# While empty, the form opens the visitor's own email app instead.
FORM_URL = "https://script.google.com/macros/s/AKfycbxLcrJBXYNZfnV9-lGBj3arhqVD3fp89eLcApnTWm84isDA0j11oSiFBIVazhyZa5UkKA/exec"
MAPS = "https://www.google.com/maps/search/?api=1&query=276+5th+Ave+New+York+NY+10001"

# Open to search engines since December 2026. These pages stay out of search results:
NOINDEX = {"pay.html", "404.html"}
DOMAIN = "https://victoriavonberg.com"
PAGES = []  # filled in by page(), used for sitemap.xml

# Who and where, for search engines (schema.org). Keep in step with what the pages say.
PRACTICE = {
    "@type": "MedicalBusiness", "@id": DOMAIN + "/#practice", "name": "Victoria von Berg, LCSW",
    "description": "Psychotherapy and mental health evaluations for adults, on Fifth Avenue in Manhattan and by telehealth across New York State.",
    "url": DOMAIN + "/", "telephone": TEL, "email": EMAIL, "hasMap": MAPS,
    "image": [DOMAIN + "/assets/og.jpg", DOMAIN + "/assets/office.jpg"], "logo": DOMAIN + "/assets/icon-192.png",
    "address": {"@type": "PostalAddress", "streetAddress": ADDR1, "addressLocality": "New York",
                "addressRegion": "NY", "postalCode": "10001", "addressCountry": "US"},
    "areaServed": {"@type": "State", "name": "New York"}, "availableLanguage": ["English", "Russian"],
    "isAcceptingNewPatients": True, "founder": {"@id": DOMAIN + "/#victoria"}}
PERSON = {
    "@type": "Person", "@id": DOMAIN + "/#victoria", "name": "Victoria von Berg", "honorificSuffix": "LCSW",
    "jobTitle": "Psychotherapist", "url": DOMAIN + "/about", "image": DOMAIN + "/assets/victoria-von-berg.jpg",
    "worksFor": {"@id": DOMAIN + "/#practice"}, "knowsLanguage": ["en", "ru"],
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "Columbia University School of Social Work"},
    "hasCredential": {"@type": "EducationalOccupationalCredential", "credentialCategory": "license",
                      "name": "Licensed Clinical Social Worker (LCSW), New York State"}}


def schema(file, title, desc, service):
    here, plain = DOMAIN + url(file), lambda t: htmllib.unescape(re.sub(r"<[^>]+>", "", t))
    graph = [{"@type": "AboutPage" if file == "about.html" else "ContactPage" if file == "contact.html" else "WebPage",
              "@id": here + "#page", "url": here, "name": plain(title), "description": plain(desc), "inLanguage": "en",
              "isPartOf": {"@id": DOMAIN + "/#site"}, "about": {"@id": DOMAIN + "/#practice"}},
             {"@type": "WebSite", "@id": DOMAIN + "/#site", "url": DOMAIN + "/", "name": "Victoria von Berg, LCSW",
              "publisher": {"@id": DOMAIN + "/#practice"}}, PRACTICE, PERSON]
    if service:
        graph.append({"@type": "Service", "@id": here + "#service", "name": plain(service), "description": plain(desc),
                      "url": here, "provider": {"@id": DOMAIN + "/#practice"}, "areaServed": {"@type": "State", "name": "New York"}})
        trail = [("Home", "/"), ("Services", "/services"), (plain(service), url(file))]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": DOMAIN + u} for i, (n, u) in enumerate(trail, 1)]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")


def portrait():
    return ('<img src="assets/victoria-von-berg-1000.webp" srcset="assets/victoria-von-berg-600.webp 600w, assets/victoria-von-berg-1000.webp 1000w" '
            'sizes="(max-width:900px) 90vw, 480px" alt="Victoria von Berg, LCSW, psychotherapist in New York City" width="1000" height="1500" fetchpriority="high">')


def office():
    return ('<img class="office" src="assets/office-1400.webp" srcset="assets/office-700.webp 700w, assets/office-1400.webp 1400w" '
            'sizes="(max-width:900px) 90vw, 560px" alt="Victoria von Berg in her therapy office on Fifth Avenue, Manhattan" width="1400" height="933" loading="lazy">')


NAV = [("index.html", "Home"), ("about.html", "About"), ("services.html", "Services"),
       ("insurance.html", "Insurance & fees"), ("pay.html", "Pay")]  # contact.html is the menu's "Request an appointment" button

# One page per service: service id -> file name
SVC_PAGE = {"assessment": "services/initial-assessment.html", "evaluation": "services/evaluations.html",
            "therapy": "services/psychotherapy.html", "integrative": "services/integrative-therapy.html",
            "telehealth": "services/telehealth.html"}


def page(file, title, desc, body, service=None):
    if file not in NOINDEX:
        PAGES.append(file)
    robots = "noindex" if file in NOINDEX else "index, follow, max-image-preview:large"
    def cur(h):
        if h == file:
            return " aria-current=page"
        return " aria-current=true" if h == "services.html" and file in SVC_PAGE.values() else ""
    nav = "".join(f'<a href="{h}"{cur(h)}>{t}</a>' for h, t in NAV)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Victoria von Berg, LCSW">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://victoriavonberg.com/assets/og.jpg">
<meta property="og:url" content="https://victoriavonberg.com{url(file)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://victoriavonberg.com{url(file)}">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="icon" href="assets/icon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="assets/icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Mulish:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<script type="application/ld+json">{schema(file, title, desc, service)}</script>
</head>
<body>
<div class="topbar"><div class="wrap">
  <span>New York State LCSW · In person on Fifth Avenue and by telehealth statewide</span>
  <a href="tel:{TEL}">{PHONE}</a>
</div></div>
<header class="site"><div class="wrap">
  <a class="brand" href="index.html"><span class="name">Victoria von Berg</span><span class="sub">LCSW · Psychotherapist</span></a>
  <button class="menu" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav id="nav">{nav}<a class="btn small" href="contact.html">Request an appointment</a></nav>
</div></header>
<main>
{body}
</main>
<footer class="site"><div class="wrap cols">
  <div>
    <p class="fname">Victoria von Berg</p>
    <p>Mental Health Care<br>{ADDR1}<br>{ADDR2}</p>
    <p><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
  </div>
  <div>
    <p class="fh">Care</p>
    <a href="services/initial-assessment.html">Initial clinical assessment</a>
    <a href="services/psychotherapy.html">Individual psychotherapy</a>
    <a href="services/integrative-therapy.html">Holistic integrative therapy</a>
    <a href="services/evaluations.html">Evaluations &amp; diagnosis</a>
    <a href="services/telehealth.html">Telehealth therapy</a>
  </div>
  <div>
    <p class="fh">Practice</p>
    <a href="about.html">About Victoria</a>
    <a href="insurance.html">Insurance &amp; fees</a>
    <a href="pay.html">Make a payment</a>
    <a href="insurance.html#faq">FAQ</a>
    <a href="contact.html">New client inquiry</a>
  </div>
  <div>
    <p class="fh">Hours</p>
    <p>By appointment<br>Monday to Friday</p>
    <p class="crisis">In a crisis, call or text <a href="tel:988">988</a> or call <a href="tel:911">911</a>. This practice does not provide emergency services.</p>
  </div>
</div>
<div class="wrap legal">© 2026 Victoria von Berg, LCSW · Psychotherapist, New York State</div>
</footer>
<script src="main.js"></script>
</body>
</html>"""
    up = "../" * file.count("/")

    def local(m):  # page and file links are written relative to the site root; make them work from any folder
        attr, path = m[1], m[2]
        if not CLEAN:
            return attr + up + path
        return attr + (url(path) if path.endswith(".html") else "/" + path)
    html = re.sub(r"""((?:href|src)=["'])((?:[\w-]+/)*[\w-]+\.(?:html|css|js|jpg|webp|png|svg))(?=["'#])""", local, html)
    html = re.sub(r"(?<=[\"\s])assets/(?=[\w-]+\.webp \d+w)", "/assets/" if CLEAN else up + "assets/", html)
    html = html.replace('style.css"', f'style.css?v={VERSION}"').replace('main.js"', f'main.js?v={VERSION}"')
    (OUT / file).parent.mkdir(parents=True, exist_ok=True)
    (OUT / file).write_text(html)


def cta(h="Ready to begin?", p="New clients are welcome. Send a short inquiry and we will reply within one business day to arrange your first visit."):
    return f"""<section class="band cta"><div class="wrap narrow">
  <h2>{h}</h2><p>{p}</p>
  <p class="actions"><a class="btn light" href="contact.html">Request an appointment</a><a class="link light" href="tel:{TEL}">or call {PHONE}</a></p>
</div></section>"""


SERVICES = [
    ("assessment", "Initial clinical assessment",
     "Your first visit is a billable clinical appointment to understand your history, what brings you in now, and what you want to change.",
     ["A careful review of your history, symptoms and goals",
      "Screening for anxiety, depression, attention and mood concerns",
      "A clear, written plan of care you can take with you",
      "Referrals for medication management and other care, as needed"],
     "Anyone starting care, returning to therapy, or unsure what kind of help they need."),
    ("evaluation", "Comprehensive evaluations &amp; diagnosis",
     "In-depth clinical evaluations with an emphasis on comprehensive, accurate diagnosis, because the right care starts with the right understanding.",
     ["Comprehensive diagnostic assessment and second opinions",
      "ADHD and adult autism evaluations",
      "Clinical emotional support animal (ESA) evaluations",
      "Mental health leave of absence (MHLA) and disability leave evaluations",
      "Documentation for work or school accommodations, when clinically appropriate",
      "Written summary with diagnosis, recommendations and referrals"],
     "Adults who need a clear diagnosis, a second opinion, or clinical documentation for work, school, leave or housing."),
    ("therapy", "Individual psychotherapy",
     "Ongoing, one-to-one therapy with the same clinician, so your care builds on itself from week to week.",
     ["Weekly or biweekly sessions, in person or by video",
      "Practical tools for anxiety, mood and stress",
      "Room to work through relationships, loss and life transitions",
      "Regular check-ins on progress toward your goals"],
     "Adults who want consistent, thoughtful support and a clinician who knows their story."),
    ("integrative", "Holistic integrative therapy",
     "Psychotherapy that looks at the whole person: mind, body and the way you live.",
     ["Lifestyle foundations: sleep, nutrition, movement and stress",
      "Evidence-informed guidance on supplements and herbs, coordinated with your physician",
      "Mind-body practices that support mood and resilience",
      "Combined with talk therapy and, when needed, medication management referrals"],
     "Adults who want a whole-person approach, on its own or alongside conventional care."),
    ("telehealth", "Telehealth therapy",
     "The same continuity of care, by secure video, wherever you are in New York State.",
     ["Secure, private video sessions",
      "Available to residents anywhere in New York State",
      "Easy to combine with in-office visits",
      "A good fit for demanding schedules"],
     "New York residents who prefer care from home or the office."),
]

CONCERNS = ["Anxiety and worry", "Depression and low mood", "Stress and burnout",
            "Relationship difficulties", "Life transitions", "Grief and loss",
            "Self-esteem and confidence", "Questions about adult ADHD or autism",
            "Work and performance pressure", "Life between countries and cultures"]


def card(s):
    sid, name, lead, bullets, who = s
    lis = "".join(f"<li>{b}</li>" for b in bullets)
    return f"""<article class="card">
  <h3>{name}</h3><p>{lead}</p><ul>{lis}</ul>
  <p class="who"><strong>Who is this for?</strong> {who}</p>
  <a class="link" href="{SVC_PAGE[sid]}" aria-label="Learn more: {name}">Learn more</a>
</article>"""


chips = "".join(f"<li>{c}</li>" for c in CONCERNS)

# ---------------- HOME ----------------
home = f"""
<section class="hero"><div class="wrap grid">
  <div class="copy">
    <p class="kicker">Mental health care on Fifth Avenue, New York</p>
    <h1>Primary care for your mental health.</h1>
    <p class="lede">One clinician who knows your story. Victoria von Berg, LCSW, brings assessment, psychotherapy, and referrals together so you do not have to start over at every step.</p>
    <p class="actions"><a class="btn" href="contact.html">Request an appointment</a><a class="link" href="about.html">Meet Victoria</a></p>
  </div>
  <figure class="portrait">{portrait()}</figure>
</div></section>

<section class="band"><div class="wrap two">
  <div>
    <h2>A boutique practice built around continuity of care</h2>
  </div>
  <div>
    <p>We bring the continuity of primary care to mental health: Victoria starts with a thorough assessment, provides ongoing psychotherapy, and coordinates with your other clinicians with your permission. This approach complements medical primary care; it does not replace it.</p>
  </div>
</div>
<div class="wrap pillars">
  <div><h3>Understand</h3><p>A comprehensive first assessment of your history, what is happening now, and what you want for yourself.</p></div>
  <div><h3>Treat</h3><p>Psychotherapy tailored to you, in person on Fifth Avenue or by secure video across New York.</p></div>
  <div><h3>Coordinate</h3><p>When medication may help, we refer you to trusted psychiatric providers for medication management, and with your consent work alongside them and your physician.</p></div>
</div></section>

<section class="band tint"><div class="wrap meet">
  <div>
    <h2>Meet Victoria von Berg</h2>
    <p class="role">Founder &amp; CEO · LCSW · Psychotherapist</p>
    <p>Victoria trained in advanced clinical practice at Columbia University School of Social Work in New York City and is licensed in New York State. Her work centers on comprehensive mental health evaluation, individual psychotherapy and holistic integrative therapy for adults, with particular attention to professionals, women at a crossroads, and people who have felt unheard elsewhere.</p>
    <p>She founded her practice on a simple idea: care for the mind should be as thorough, personal and respectful as the best of medicine.</p>
    <p><a class="btn ghost" href="about.html">Read Victoria's story</a></p>
  </div>
  <ul class="creds">
    <li><span>Education</span>Columbia University School of Social Work, New York City: Master of Social Work, Advanced Clinical Practice</li>
    <li><span>License</span>Licensed Clinical Social Worker (LCSW), New York State</li>
        <li><span>Languages</span>Sessions in English and Russian</li>
  </ul>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><h2>Ways we can work together</h2><a class="link" href="services.html">All services</a></div>
  <div class="cards">{''.join(card(s) for s in SERVICES[:4])}</div>
</div></section>

<section class="band tint"><div class="wrap two">
  <div><h2>What we help with</h2><p>Adults 18 and older come to the practice for many reasons. A few of the most common:</p></div>
  <ul class="chips">{chips}</ul>
</div></section>

<section class="band"><div class="wrap steps">
  <h2>Getting started</h2>
  <ol>
    <li><h3>Send an inquiry</h3><p>Tell us briefly what you are looking for. No sensitive details needed yet.</p></li>
    <li><h3>We reply within one business day</h3><p>To answer questions, check your insurance and find a time.</p></li>
    <li><h3>Your first visit</h3><p>A billable clinical appointment, in person or by video.</p></li>
    <li><h3>A plan of care</h3><p>You leave knowing what we recommend, and why.</p></li>
  </ol>
</div></section>

<section class="band tint"><div class="wrap two">
  <div>
    <h2>Insurance &amp; payment</h2>
    <p>We work with insurance and accept FSA and HSA cards. For out-of-network plans we provide superbills for reimbursement, and we are glad to help you check your benefits before your first visit.</p>
    <h3>Pay securely with Ivy Pay</h3>
    <p>Save your credit, debit, FSA or HSA card once with Ivy Pay, a HIPAA-secure payment app made for therapists. Ivy will text you an invitation to get set up.</p>
    <p class="actions"><a class="btn" href="pay.html">Make a payment</a><a class="link" href="insurance.html">Insurance &amp; fees</a></p>
  </div>
  <div class="visit">
    {office()}
    <h2>Visit the office</h2>
    <p class="addr">{ADDR1}<br>{ADDR2}</p>
    <p>On Fifth Avenue between the Flatiron District and NoMad, near the 28th Street R/W and 6 trains.</p>
    <p><a class="link" href="{MAPS}" rel="noopener">Get directions</a></p>
  </div>
</div></section>
{cta()}
"""
page("index.html", "Psychotherapist in NYC | Victoria von Berg, LCSW",
     "Therapy and mental health evaluations for adults with Victoria von Berg, LCSW. See her on Fifth Avenue in Manhattan or by video anywhere in New York State.",
     home)

# ---------------- ABOUT ----------------
about = f"""
<section class="hero about"><div class="wrap grid">
  <div class="copy">
    <p class="kicker">About</p>
    <h1>Victoria von Berg</h1>
    <p class="role big">Founder &amp; CEO · LCSW · Psychotherapist</p>
    <p class="lede">Victoria is a New York State Licensed Clinical Social Worker (LCSW), a psychotherapist trained at Columbia University in New York City, and the founder of a boutique mental health practice on Fifth Avenue. She sees adults in person in Manhattan and by telehealth across New York State.</p>
  </div>
  <figure class="portrait">{portrait()}</figure>
</div></section>

<section class="band"><div class="wrap prose">
  <h2>Training &amp; credentials</h2>
  <p>Victoria earned her Master of Social Work in Advanced Clinical Practice at Columbia University School of Social Work in New York City, where her training focused on clinical assessment and psychotherapy with adults. She is licensed in New York State as a Licensed Clinical Social Worker (LCSW).</p>

  <h2>Philosophy of care</h2>
  <p>Victoria brings the continuity of primary care to mental health by getting to know you and following your progress over time. She begins with a careful assessment, because the right help depends on an accurate understanding of what is going on.</p>
  <p>From there, care is collaborative. You set the goals; she brings clinical structure, honest feedback and evidence-based tools. Each stage ends with clarity about what comes next. And when other professionals are part of your care, she coordinates with them, with your permission, so you don't have to carry your story from office to office.</p>
  <p>Her approach is holistic and integrative. Alongside psychotherapy, she looks at the foundations that shape mood and resilience, including sleep, nutrition, movement and stress, and can discuss the role of supplements and herbs, always coordinated with your physician. When medication may help, she refers to trusted psychiatric providers for medication management.</p>
  <p>The practice is intentionally small. Privacy, punctuality and a calm, unhurried room are part of the treatment.</p>

  <h2>Areas of focus</h2>
  <ul class="chips">{chips}</ul>

  <h2>Professional experience</h2>
  <p>Before establishing her current practice, Victoria founded a New York practice dedicated to comprehensive mental health evaluations and second-opinion assessments for adults, including documentation for work and school accommodations. That experience shapes her emphasis on thorough assessment and clear, practical recommendations.</p>

  <h2>Education</h2>
  <ul class="plain">
    <li><strong>Columbia University School of Social Work</strong>, New York City: Master of Social Work, Advanced Clinical Practice</li>
  </ul>

  <h2>Languages</h2>
  <p>Sessions are available in English and Russian.</p>
</div></section>
{cta("Request a first appointment", f"Call {PHONE} or send a short inquiry. Victoria sees clients in person on Fifth Avenue and by telehealth across New York State.")}
"""
page("about.html", "About Victoria von Berg, LCSW | Manhattan Psychotherapist",
     "Meet Victoria von Berg, LCSW, a Columbia University-trained psychotherapist who sees adults in Manhattan and online, in English and Russian.", about)

# ---------------- SERVICES ----------------
blocks = ""
for sid, name, lead, bullets, who in SERVICES:
    lis = "".join(f"<li>{b}</li>" for b in bullets)
    blocks += f"""<article class="svc" id="{sid}">
  <h2><a href="{SVC_PAGE[sid]}">{name}</a></h2>
  <div class="two">
    <div><p class="lede">{lead}</p><p><strong>Who is this for?</strong> {who}</p>
    <p><a class="link" href="{SVC_PAGE[sid]}" aria-label="Learn more: {name}">Learn more</a></p></div>
    <ul>{lis}</ul>
  </div>
</article>"""
services = f"""
<section class="band intro"><div class="wrap narrow">
  <p class="kicker">Services</p>
  <h1>Care that starts with understanding</h1>
  <p class="lede">Care starts with an initial clinical assessment. Together, you and Victoria decide what fits: ongoing psychotherapy, an in-depth evaluation, or a referral to the right specialist.</p>
</div></section>
<section class="band"><div class="wrap">{blocks}</div></section>
<section class="band tint"><div class="wrap two">
  <div><h2>What we help with</h2><p>The practice sees adults 18 and older. If what you're facing isn't listed, ask: if we're not the right fit, we'll help you find who is.</p></div>
  <ul class="chips">{chips}</ul>
</div></section>
<section class="band"><div class="wrap prose">
  <h2>What to expect at your first visit</h2>
  <p>Your first visit is a billable clinical appointment. Victoria will ask about what brings you in, your history, your health and the people in your life, and what you'd like to be different. You are welcome to bring notes, prior records or questions.</p>
  <p>By the end, you will have a clear recommendation for next steps. There is no obligation to continue.</p>
  <p class="note">Guidance on supplements, herbs and lifestyle is part of an integrative psychotherapy approach and is coordinated with your physician. It does not replace medical care.</p>
  <p class="note">Psychotherapists do not prescribe medication. When medication may help, Victoria offers referrals to trusted psychiatric providers for medication management and coordinates with them and your primary care physician.</p>
</div></section>
{cta()}
"""
page("services.html", "Therapy & Evaluations in Manhattan | Victoria von Berg, LCSW",
     "Individual therapy, ADHD and adult autism evaluations, second opinions, integrative therapy and telehealth for adults in New York.", services)
if CLEAN:  # so /services/ (with a slash) also opens, now that there is a services/ folder
    (OUT / "services").mkdir(exist_ok=True)
    (OUT / "services" / "index.html").write_text((OUT / "services.html").read_text())

# ---------------- ONE PAGE PER SERVICE ----------------
# detail = (section heading, intro, [(anchor, heading, text), ...])
DETAIL = {
    "assessment": dict(
        title="Mental Health Assessment in NYC | Victoria von Berg, LCSW",
        desc="Not sure where to start? Your first visit is a clinical assessment with Victoria von Berg, LCSW, in Manhattan or by video, with a clear plan of care.",
        detail=("What we talk about", "The first visit is a conversation, at your pace. You decide how much to share.", [
            ("", "What brings you in", "What has been happening, how long it has been going on, and how it affects your days."),
            ("", "Your history", "Your health, your family and relationships, and any care you have had before, including what helped and what didn't."),
            ("", "How you are doing now", "Screening for anxiety, depression, attention and mood concerns."),
            ("", "What you want to change", "Your goals, in your own words. They shape the plan."),
        ]),
        steps=("How it works", [
            ("Before", "Send a short inquiry. We reply within one business day to find a time and check your insurance."),
            ("During", "You meet with Victoria, in person or by video. You are welcome to bring notes, prior records or questions, but none are required."),
            ("After", "You have a clear, written plan of care and any referrals you need. There is no obligation to continue."),
        ]),
        faq=[
            ("Is the first visit free?", "No. It is a billable clinical appointment. We'll check your insurance or share the fee before you book."),
            ("Do I need to know what kind of help I want?", "No. Helping you work that out is what the first visit is for."),
            ("Can my first visit be by video?", "Yes, as long as you are in New York State at the time of the visit."),
            ("Will I get a diagnosis at the first visit?", "It depends on what brings you in. If the question needs a closer look, Victoria may recommend a <a href='services/evaluations.html'>comprehensive evaluation</a>."),
        ]),
    "evaluation": dict(
        title="Adult Mental Health Evaluations NYC | Victoria von Berg, LCSW",
        desc="Adult ADHD and autism evaluations, diagnostic assessments, second opinions and workplace accommodations in Manhattan, with Victoria von Berg, LCSW.",
        detail=("Types of evaluations", "Not sure which one you need? Tell us what you need it for, and we'll help you choose.", [
            ("diagnostic", "Diagnostic assessment", "A full look at your symptoms, history and daily life, to understand what is going on and what may help."),
            ("second-opinion", "Second opinions", "A fresh review when a diagnosis doesn't seem to fit, or treatment hasn't helped the way you hoped."),
            ("adhd", "Adult ADHD", "For lifelong or newly noticed trouble with focus, organization or follow-through, including whether something else, such as anxiety or poor sleep, may explain it."),
            ("autism", "Adult autism", "For adults who have long wondered whether autism explains how they experience social life, routine or the senses."),
            ("esa", "Emotional support animal (ESA)", "A clinical evaluation of whether an emotional support animal is part of appropriate care for you, most often for housing."),
            ("leave", "Mental health and disability leave", "An evaluation for a mental health leave of absence (MHLA) or disability leave, when your health is affecting your ability to work."),
            ("accommodations", "Work and school accommodations", "Documentation of how a condition affects you, and which adjustments may help, when clinically appropriate."),
        ]),
        steps=("How it works", [
            ("Initial assessment", "Every new client begins with a <a href='services/initial-assessment.html'>first visit</a>, where we agree on the question you need answered."),
            ("Evaluation", "An in-depth clinical evaluation focused on that question. Prior records are helpful if you have them."),
            ("Written summary", "Your diagnosis, if there is one, with recommendations and referrals."),
        ]),
        faq=[
            ("Is a letter or diagnosis guaranteed?", "No. The evaluation comes first, and documentation is provided only when it is clinically appropriate."),
            ("Who decides whether my leave or accommodation is approved?", "Your employer, school, insurer or landlord. Our part is an honest clinical evaluation and, when appropriate, clear documentation."),
            ("Can you prescribe medication if I'm diagnosed?", "No. Psychotherapists do not prescribe. When medication may help, Victoria refers you to trusted psychiatric providers for medication management."),
            ("Does insurance cover evaluations?", "It depends on your plan. Send us the plan name and we'll check your benefits before your first visit."),
        ]),
    "therapy": dict(
        title="Individual Therapy in Manhattan | Victoria von Berg, LCSW",
        desc="One-to-one therapy for anxiety, depression, stress, relationships and life changes, with Victoria von Berg, LCSW, on Fifth Avenue or by video.",
        detail=("What therapy can help with", "People come for many reasons. These are some of the most common.", [
            ("", "Anxiety, mood and stress", "Practical tools for worry, low mood and burnout, and time to understand what keeps them going."),
            ("", "Relationships", "Patterns that repeat, conflict that doesn't resolve, or feeling unheard by the people close to you."),
            ("", "Loss and life transitions", "Grief, divorce, a new role, a move, or a life between countries and cultures."),
            ("", "Confidence and work", "Self-esteem, performance pressure, and the gap between how things look and how they feel."),
        ]),
        steps=("How it works", [
            ("Start with an assessment", "A <a href='services/initial-assessment.html'>first visit</a> to understand what you need."),
            ("Meet regularly", "Weekly or biweekly sessions with Victoria, in person or by video."),
            ("Check in on progress", "We review your goals together along the way and adjust the plan when something isn't working."),
        ]),
        faq=[
            ("How long does therapy take?", "There is no set length. You and Victoria review your progress and decide together."),
            ("Will I see the same person each time?", "Yes. You see Victoria at every session."),
            ("Can I switch between office and video?", "Yes. Many people combine the two. See <a href='services/telehealth.html'>telehealth therapy</a>."),
            ("What if medication might help?", "Victoria refers you to trusted psychiatric providers and, with your consent, works alongside them and your physician."),
        ]),
    "integrative": dict(
        title="Holistic & Integrative Therapy NYC | Victoria von Berg, LCSW",
        desc="Whole-person therapy in Manhattan: talk therapy together with sleep, nutrition, movement and mind-body practices. Victoria von Berg, LCSW.",
        detail=("What we look at", "Mood and resilience depend on more than thoughts. Alongside talk therapy, we look at the foundations.", [
            ("", "Sleep and rest", "How you sleep, what gets in the way, and habits that may help."),
            ("", "Nutrition and movement", "How eating and activity affect your energy and mood, with changes that fit your life."),
            ("", "Stress and mind-body practices", "Simple practices that help you settle your body and recover from stress."),
            ("", "Supplements and herbs", "Evidence-informed guidance, always coordinated with your physician, because some interact with medications."),
        ]),
        steps=("How it works", [
            ("Start with an assessment", "A <a href='services/initial-assessment.html'>first visit</a> that covers your health and daily life as well as your mood."),
            ("Choose a few changes", "You and Victoria pick what matters most, so it stays manageable."),
            ("Build on what works", "We keep what helps, drop what doesn't, and continue alongside talk therapy."),
        ]),
        faq=[
            ("Does this replace medical care or medication?", "No. It works alongside your medical care. Please don't start, stop or change a medication or supplement without talking to your physician."),
            ("Do I have to take supplements?", "No. They are optional, and many people don't use them."),
            ("Can I combine it with regular therapy?", "Yes. Integrative therapy includes talk therapy, and you can focus on either one."),
        ],
        note="Guidance on supplements, herbs and lifestyle is part of an integrative psychotherapy approach and is coordinated with your physician. It does not replace medical care."),
    "telehealth": dict(
        title="Online Therapy in New York State | Victoria von Berg, LCSW",
        desc="Secure video therapy for adults anywhere in New York State with Victoria von Berg, LCSW. Combine it with visits to her Manhattan office.",
        detail=("What you'll need", "Video sessions are simple to set up.", [
            ("", "To be in New York State", "You need to be in the state at the time of each session, because that is where Victoria is licensed."),
            ("", "A private space", "Somewhere you can talk freely. A closed door and headphones help."),
            ("", "A device with a camera", "A phone, tablet or computer with a steady internet connection."),
            ("", "A backup phone number", "So we can reach you if the connection drops."),
        ]),
        steps=("How it works", [
            ("Request an appointment", "Choose telehealth on the <a href='contact.html'>inquiry form</a>. We reply within one business day."),
            ("Meet by video", "Your first visit is a clinical appointment, the same as in the office."),
            ("Continue your way", "Stay with video, come to Fifth Avenue, or combine the two."),
        ]),
        faq=[
            ("What if I'm traveling outside New York?", "We can't hold a session while you are out of state, but we're glad to reschedule. Please give at least 24 hours' notice."),
            ("Does insurance cover telehealth?", "It depends on your plan. Send us the plan name and we'll check your benefits before your first visit."),
            ("Is video right for everyone?", "Not always. If in-person care would serve you better, Victoria will tell you. This practice does not provide emergency services: in a crisis, call or text 988, or call 911."),
        ]),
}

for sid, name, lead, bullets, who in SERVICES:
    d = DETAIL[sid]
    lis = "".join(f"<li>{b}</li>" for b in bullets)
    dh, dp, items = d["detail"]
    grid = "".join(f'<div{f" id={chr(34)}{a}{chr(34)}" if a else ""}><h3>{h}</h3><p>{t}</p></div>' for a, h, t in items)
    sh, steps = d["steps"]
    ol = "".join(f"<li><h3>{h}</h3><p>{t}</p></li>" for h, t in steps)
    qs = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in d["faq"])
    note = f'<p class="note after">{d["note"]}</p>' if "note" in d else ""
    others = "".join(f'<li><a href="{SVC_PAGE[o[0]]}">{o[1]}</a></li>' for o in SERVICES if o[0] != sid)
    body = f"""
<section class="band intro"><div class="wrap narrow">
  <p class="kicker"><a href="services.html">Services</a></p>
  <h1>{name}</h1>
  <p class="lede">{lead}</p>
  <p class="actions"><a class="btn" href="contact.html">Request an appointment</a><a class="link" href="tel:{TEL}">or call {PHONE}</a></p>
</div></section>
<section class="band"><div class="wrap"><div class="svc two">
  <div><h2>What's included</h2><p class="who"><strong>Who is this for?</strong> {who}</p></div>
  <ul>{lis}</ul>
</div></div></section>
<section class="band tint"><div class="wrap">
  <h2>{dh}</h2><p class="lede">{dp}</p>
  <div class="items">{grid}</div>{note}
</div></section>
<section class="band"><div class="wrap steps three"><h2>{sh}</h2><ol>{ol}</ol></div></section>
<section class="band tint"><div class="wrap narrow">
  <h2>Common questions</h2>
  <div class="faq">{qs}</div>
</div></section>
<section class="band"><div class="wrap narrow">
  <h2>Other services</h2>
  <ul class="chips links">{others}</ul>
</div></section>
{cta()}
"""
    page(SVC_PAGE[sid], d["title"], d["desc"], body, service=name)

# ---------------- INSURANCE ----------------
FAQ = [
    ("Do you take my insurance?", "Please send us the name of your plan when you reach out. We'll confirm whether we are in network, or explain your out-of-network options, before your first visit."),
    ("What if you're out of network?", "Many plans reimburse part of the cost of out-of-network therapy. We provide a monthly superbill you can submit for reimbursement."),
    ("Can I use my FSA or HSA?", "Yes. Psychotherapy is generally an eligible expense, and FSA and HSA cards are accepted."),
    ("How do I pay?", "Through Ivy Pay. Ask for your link on our <a href='pay.html'>payment page</a>, and you'll get a text message inviting you to add a card on Ivy's secure page. The text comes from Ivy's own number, and you only need to add your card once. If you'd rather not receive texts, let us know."),
    ("Do you offer telehealth?", "Yes, by secure video for clients located in New York State at the time of the session."),
    ("Do you provide ESA letters or leave documentation?", "Documentation is provided only after a clinical evaluation, and only when it is clinically appropriate. The evaluation comes first; a letter is never guaranteed."),
    ("Do you prescribe medication?", "No. Psychotherapists do not prescribe, but Victoria offers referrals to trusted psychiatric providers for medication management and coordinates your care with them and your physician."),
    ("Who do you see?", "Adults 18 and older, individually."),
    ("What if I'm in crisis?", "This practice does not provide emergency services. If you are in crisis, call or text 988, call 911, or go to the nearest emergency room."),
]
faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
insurance = f"""
<section class="band intro"><div class="wrap narrow">
  <p class="kicker">Insurance &amp; fees</p>
  <h1>Clear answers about cost, before you begin</h1>
  <p class="lede">We'll help you understand your coverage and costs up front, so nothing about your care is a surprise.</p>
</div></section>
<section class="band"><div class="wrap fees">
  <div><h2>Insurance</h2><p>We work with insurance. Send us your plan name and we'll verify your benefits before your first appointment.</p></div>
  <div><h2>Out of network</h2><p>If we are out of network for your plan, we provide superbills you can submit for partial reimbursement.</p></div>
  <div><h2>FSA &amp; HSA</h2><p>FSA and HSA cards are accepted for psychotherapy services.</p></div>
  <div><h2>Self-pay</h2><p>Self-pay fees are shared when you inquire. You have the right to a Good Faith Estimate of expected charges before care begins.</p></div>
  <div><h2>Paying with Ivy Pay</h2><p>We use Ivy Pay, a HIPAA-secure payment app made for therapists. Save a credit, debit, FSA or HSA card once, and your payments are charged to it. <a href="pay.html">Make a payment</a></p></div>
  <div><h2>Cancellations</h2><p>Please give at least 24 hours' notice to cancel or reschedule, so the time can be offered to someone else.</p></div>
</div></section>
<section class="band tint" id="faq"><div class="wrap narrow">
  <h2>Frequently asked questions</h2>
  <div class="faq">{faq}</div>
</div></section>
{cta("Questions about coverage?", "Send your plan name with your inquiry and we'll check your benefits for you.")}
"""
page("insurance.html", "Therapy Insurance & Fees | Victoria von Berg, LCSW",
     "How insurance, out-of-network superbills, FSA and HSA cards and self-pay work at Victoria von Berg's Manhattan therapy practice.", insurance)

# ---------------- PAY ----------------
pay = f"""
<section class="band intro"><div class="wrap narrow">
  <p class="kicker">Payments</p>
  <h1>Make a payment</h1>
  <p class="lede">We take payments through Ivy Pay, a HIPAA-secure app made for therapists. Text us for your link, and you can pay from your phone.</p>
  <p class="actions"><a class="btn" href="{SMS}">Text us for a payment link</a></p>
  <p>Not on your phone? Text or call <a href="tel:{TEL}">{PHONE}</a> and ask for an Ivy Pay link.</p>
</div></section>
<section class="band"><div class="wrap steps three">
  <h2>How it works</h2>
  <ol>
    <li><h3>Ask for your link</h3><p>Tap the button, add your name and press send.</p></li>
    <li><h3>Open the text from Ivy</h3><p>It comes from Ivy's own number, not ours, and mentions Ivy.</p></li>
    <li><h3>Add your card</h3><p>Use a credit, debit, FSA or HSA card. You only need to do this once.</p></li>
  </ol>
</div></section>
<section class="band tint"><div class="wrap narrow">
  <h2>Already paid with Ivy?</h2>
  <p>Your card is on file, so there is nothing more to do. To change your card, open the link in your Ivy invitation text again.</p>
  <p class="note">For your privacy, please don't text us card numbers or health details.</p>
</div></section>
"""
page("pay.html", "Make a Payment | Victoria von Berg, LCSW",
     "Pay by credit, debit, FSA or HSA card with Ivy Pay.", pay)

# ---------------- CONTACT ----------------
contact = f"""
<section class="band intro"><div class="wrap narrow">
  <p class="kicker">Contact</p>
  <h1>Request an appointment</h1>
  <p class="lede">Send a short note and we'll reply within one business day. Your first visit is a billable clinical appointment. Please don't include detailed health information in your inquiry.</p>
</div></section>
<section class="band"><div class="wrap contact">
  <form id="inquiry" novalidate>
    <label>Full name<input name="fullname" autocomplete="name" required></label>
    <div class="row">
      <label>Email<input name="email" type="email" autocomplete="email" required></label>
      <label>Phone<input name="phone" type="tel" autocomplete="tel"></label>
    </div>
    <div class="row">
      <label>Preferred format<select name="format"><option>In person on Fifth Avenue</option><option>Telehealth (New York State)</option><option>Either</option></select></label>
      <label>Insurance plan (optional)<input name="insurance"></label>
    </div>
    <label>What are you looking for?<textarea name="message" rows="5" placeholder="For example: therapy for anxiety, a second-opinion evaluation, a question about insurance"></textarea></label>
    <p class="hp" aria-hidden="true" style="position:absolute;left:-9999px"><label>Website<input name="website" tabindex="-1" autocomplete="off" readonly data-1p-ignore data-lpignore="true"></label></p>
    <label class="check"><input type="checkbox" name="adult" value="yes" required> I am 18 or older and I understand this form is not for emergencies.</label>
    <button class="btn" type="submit">Send inquiry</button>
    <p class="status" role="status" aria-live="polite"></p>
  </form>
  <aside>
    {office()}
    <h2>Office</h2>
    <p class="addr">{ADDR1}<br>{ADDR2}</p>
    <p><a class="link" href="{MAPS}" rel="noopener">Get directions</a></p>
    <h2>Phone &amp; email</h2>
    <p><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <h2>Hours</h2>
    <p>By appointment, Monday to Friday</p>
    <p class="crisis">If you are in crisis, call or text <a href="tel:988">988</a>, call <a href="tel:911">911</a>, or go to the nearest emergency room.</p>
  </aside>
</div></section>
"""
page("contact.html", "Book a Therapy Appointment in NYC | Victoria von Berg, LCSW",
     "Request a therapy appointment with Victoria von Berg, LCSW, at 276 Fifth Avenue near 28th Street or by video. We reply within one business day.", contact)

# Shown for addresses that don't exist
page("404.html", "Page not found | Victoria von Berg, LCSW", "This page doesn't exist.", """
<section class="band intro"><div class="wrap narrow">
  <h1>We can't find that page</h1>
  <p class="lede">It may have moved. These should help:</p>
  <p class="actions"><a class="btn" href="services.html">See all services</a><a class="link" href="index.html">Home page</a><a class="link" href="contact.html">Request an appointment</a></p>
</div></section>
""")

(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                 + "".join(f"  <url><loc>{DOMAIN}{url(f)}</loc></url>\n" for f in PAGES) + "</urlset>\n")

(OUT / "main.js").write_text(f"""{{
// Old links such as /services.html still open; show the clean address instead.
if(/(^|\\.)victoriavonberg\\.com$/.test(location.hostname)&&/\\.html$/.test(location.pathname))
  history.replaceState(null,'',location.pathname.replace(/index\\.html$/,'').replace(/\\.html$/,'')+location.search+location.hash);
const b=document.querySelector('.menu'),n=document.getElementById('nav');
if(b)b.addEventListener('click',()=>{{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)}});
const f=document.getElementById('inquiry');
if(f)f.addEventListener('submit',async e=>{{
  e.preventDefault();
  const s=f.querySelector('.status'),btn=f.querySelector('button[type=submit]'),say=(t,bad)=>{{s.textContent=t;s.classList.toggle('bad',!!bad)}};
  if(btn.disabled)return;
  if(!f.fullname.value.trim()||!f.email.checkValidity()||!f.email.value||!f.adult.checked){{say('Please add your name, a valid email, and confirm the checkbox.',true);return}}
  const d=new FormData(f),url='{FORM_URL}';
  if(!url){{
    const body=['Name: '+d.get('fullname'),'Email: '+d.get('email'),'Phone: '+(d.get('phone')||''),'Format: '+d.get('format'),'Insurance: '+(d.get('insurance')||''),'',d.get('message')||''].join('\\n');
    location.href='mailto:{EMAIL}?subject='+encodeURIComponent('New client inquiry')+'&body='+encodeURIComponent(body);
    say('Your email app should open with the message ready to send. If it does not, write to {EMAIL} or call {PHONE}.');return;
  }}
  const label=btn.textContent;btn.disabled=true;btn.textContent='Sending…';say('');
  const stop=new AbortController(),timer=setTimeout(()=>stop.abort(),30000);
  try{{
    const r=await fetch(url,{{method:'POST',body:new URLSearchParams(d),signal:stop.signal}}),j=await r.json();
    if(j.error==='invalid'){{say('Please check your name and email address, then try again.',true);btn.disabled=false;btn.textContent=label;return}}
    if(!j.ok)throw 0;
    const t=document.createElement('div');t.className='sent';t.tabIndex=-1;t.setAttribute('role','status');
    t.innerHTML='<h2>Thank you. Your inquiry has been sent.</h2><p>We will reply within one business day. If you need us sooner, call <a href="tel:{TEL}">{PHONE}</a>.</p><p>If you are in crisis, call or text <a href="tel:988">988</a> or call <a href="tel:911">911</a>.</p>';
    f.replaceWith(t);t.focus({{preventScroll:true}});t.scrollIntoView({{block:'center'}});
  }}catch(x){{
    say('Sorry, we could not confirm that your inquiry was sent. Please call {PHONE} or write to {EMAIL}.',true);
    btn.disabled=false;btn.textContent=label;
  }}finally{{clearTimeout(timer)}}
}});
}}""")
print("built", sorted(p.name for p in OUT.iterdir()))
