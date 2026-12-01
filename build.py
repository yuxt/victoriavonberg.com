#!/usr/bin/env python3
"""Static site builder for victoriavonberg.com — shared header/footer, five pages."""
import pathlib, sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "out")
OUT.mkdir(parents=True, exist_ok=True)

SITE = "Victoria von Berg"
PHONE = "(917) 536-3710"
TEL = "+19175363710"
EMAIL = "care@victoriavonberg.com"
ADDR1 = "276 Fifth Avenue, Suite 604"
ADDR2 = "New York, NY 10001"
MAPS = "https://www.google.com/maps/search/?api=1&query=276+5th+Ave+New+York+NY+10001"

# Preview phase: keep out of search engines. Set ROBOTS = "" when going live on victoriavonberg.com.
ROBOTS = '<meta name="robots" content="noindex, nofollow">'

NAV = [("index.html", "Home"), ("about.html", "About"), ("services.html", "Services"),
       ("insurance.html", "Insurance & fees"), ("contact.html", "Contact")]


def page(file, title, desc, body):
    nav = "".join(
        f'<a href="{h}"{" aria-current=page" if h == file else ""}>{t}</a>' for h, t in NAV)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{ROBOTS}
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://victoriavonberg.com/assets/og.jpg">
<meta property="og:url" content="https://victoriavonberg.com/{'' if file == 'index.html' else file}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;1,400;1,500&family=Poppins:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="site"><div class="wrap">
  <a class="brand" href="index.html"><span class="name">Victoria von Berg</span><span class="sub">Mental Health Care <em>&amp;</em> Psychotherapy</span></a>
  <button class="menu" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav id="nav">{nav}<a class="btn small" href="contact.html">Request an appointment</a></nav>
</div></header>
<main>
{body}
</main>
<footer class="site"><div class="wrap cols">
  <div class="fbrand">
    <p class="fname">Victoria von Berg</p>
    <p>A boutique mental health practice on Fifth Avenue, New York. In person in Manhattan and by telehealth across New York State.</p>
  </div>
  <div>
    <p class="fh">Care</p>
    <a href="services.html#assessment">Initial consultation</a>
    <a href="services.html#therapy">Individual psychotherapy</a>
    <a href="services.html#integrative">Holistic integrative therapy</a>
    <a href="services.html#evaluation">Evaluations &amp; diagnosis</a>
    <a href="services.html#telehealth">Telehealth therapy</a>
  </div>
  <div>
    <p class="fh">Practice</p>
    <a href="about.html">About Victoria</a>
    <a href="insurance.html">Insurance &amp; fees</a>
    <a href="insurance.html#faq">FAQ</a>
    <a href="contact.html">New client inquiry</a>
  </div>
  <div>
    <p class="fh">Visit</p>
    <p>{ADDR1}<br>{ADDR2}</p>
    <p><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <p>By appointment<br>Monday to Friday</p>
  </div>
</div>
<div class="wrap"><p class="crisis">In a crisis, call or text <a href="tel:988">988</a> or call <a href="tel:911">911</a>. This practice does not provide emergency services.</p></div>
<div class="wrap legal"><span>© 2026 Victoria von Berg · Licensed psychotherapist, New York State</span><span>{ADDR1}, {ADDR2} · {PHONE}</span></div>
</footer>
<script src="main.js"></script>
</body>
</html>"""
    (OUT / file).write_text(html)


def cta(h="Ready to <em>begin?</em>", p="New clients are welcome. Send a short inquiry and we will reply within one business day to arrange your first visit.", eyebrow="Ready when you are"):
    return f"""<section class="band ctawrap"><div class="wrap"><div class="cta">
  <p class="eyebrow">{eyebrow}</p>
  <h2>{h}</h2><p>{p}</p>
  <p class="actions center"><a class="btn" href="contact.html">Request an appointment</a><a class="link" href="tel:{TEL}">or call {PHONE}</a></p>
  <span class="mono" aria-hidden="true">VB</span>
</div></div></section>"""


TICKER = ["Licensed in New York State", "In person on Fifth Avenue", "Telehealth across New York",
          "Trained at Columbia University", "Sessions in English and Russian",
          "FSA &amp; HSA accepted", "Reply within one business day"]


def ticker():
    items = "".join(f"<li>{t}</li>" for t in TICKER)
    return f"""<div class="ticker"><div class="track"><ul>{items}</ul><ul aria-hidden="true">{items}</ul></div></div>"""


SERVICES = [
    ("assessment", "Initial consultation &amp; assessment",
     "A 60-minute first visit to understand your history, what brings you in now, and what you want to change.",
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


def card(s, i):
    sid, name, lead, bullets, who = s
    lis = "".join(f"<li>{b}</li>" for b in bullets)
    return f"""<article class="card">
  <p class="num">0{i}.</p>
  <h3>{name}</h3><p>{lead}</p><ul>{lis}</ul>
  <p class="who"><strong>Who is this for?</strong> {who}</p>
  <a class="link" href="services.html#{sid}">Learn more</a>
</article>"""


chips = "".join(f"<li>{c}</li>" for c in CONCERNS)

# ---------------- HOME ----------------
home = f"""
<section class="hero"><div class="wrap grid">
  <div class="photos">
    <span class="blush" aria-hidden="true"></span>
    <img class="main" src="assets/victoria-von-berg.jpg" alt="Victoria von Berg, licensed psychotherapist" width="1000" height="1500">
    <img class="inset" src="assets/office.jpg" alt="Victoria von Berg in her Fifth Avenue office" width="1400" height="933">
  </div>
  <div class="copy">
    <p class="eyebrow">Mental health care on Fifth Avenue, New York</p>
    <h1>Primary care for your <em>mental health.</em></h1>
    <p class="lede">Victoria von Berg is a licensed psychotherapist trained at Columbia University in New York City, and the founder of a boutique mental health practice in Manhattan. One clinician who knows your story, for assessment, ongoing therapy and everything in between.</p>
    <p class="actions"><a class="btn" href="contact.html">Request an appointment</a><a class="link" href="about.html">Meet Victoria</a></p>
  </div>
</div></section>
{ticker()}

<section class="band stats"><div class="wrap">
  <ul class="statrow">
    <li><b>60<i>min</i></b><span>First consultation</span></li>
    <li><b>1<i>day</i></b><span>Reply to new inquiries</span></li>
    <li><b>2</b><span>Languages: English &amp; Russian</span></li>
    <li><b>NY</b><span>Telehealth statewide</span></li>
  </ul>
</div></section>

<section class="band intro center"><div class="wrap narrow">
  <p class="eyebrow">Our approach</p>
  <h2>A boutique practice built around <em>continuity of care.</em></h2>
  <span class="rule" aria-hidden="true"></span>
  <p>Most of us see a physician who knows our history, follows us over the years and works with specialists when we need them. Mental health deserves the same. This practice offers one consistent point of care: a thorough first assessment, evidence-based psychotherapy, and coordination with your doctors when you'd like it.</p>
</div>
<div class="wrap pillars">
  <div><p class="num">01.</p><h3>Understand</h3><p>A comprehensive first assessment of your history, what is happening now, and what you want for yourself.</p></div>
  <div><p class="num">02.</p><h3>Treat</h3><p>Psychotherapy tailored to you, in person on Fifth Avenue or by secure video across New York.</p></div>
  <div><p class="num">03.</p><h3>Coordinate</h3><p>When medication may help, we refer you to trusted psychiatric providers for medication management, and with your consent work alongside them and your physician.</p></div>
</div></section>

<section class="meet"><div class="mphoto"><img src="assets/victoria-von-berg.jpg" alt="Portrait of Victoria von Berg" width="1000" height="1500" loading="lazy"></div>
  <div class="mcopy">
    <p class="eyebrow">Meet Victoria</p>
    <h2>Meet <em>Victoria von Berg</em></h2>
    <p class="role">Founder &amp; CEO · Licensed Psychotherapist</p>
    <span class="rule" aria-hidden="true"></span>
    <p>Victoria trained in advanced clinical practice at Columbia University School of Social Work in New York City and is licensed in New York State. Her work centers on comprehensive mental health evaluation, individual psychotherapy and holistic integrative therapy for adults, with particular attention to professionals, women at a crossroads, and people who have felt unheard elsewhere.</p>
    <p>She founded her practice on a simple idea: care for the mind should be as thorough, personal and respectful as the best of medicine.</p>
    <ul class="creds">
      <li><span>Education</span>Columbia University School of Social Work, New York City: Master of Social Work, Advanced Clinical Practice</li>
      <li><span>License</span>Licensed psychotherapist, New York State</li>
      <li><span>Languages</span>Sessions in English and Russian</li>
    </ul>
    <p><a class="btn ghost" href="about.html">Read Victoria's story</a></p>
  </div>
</section>

<section class="band"><div class="wrap">
  <div class="head center"><p class="eyebrow">Your care</p><h2>Ways we can <em>work together</em></h2><p class="lede">Every new client begins with a consultation. <a class="link" href="services.html">All services</a></p></div>
  <div class="cards">{''.join(card(s, i + 1) for i, s in enumerate(SERVICES[:4]))}</div>
</div></section>

<section class="band blushband"><div class="wrap narrow center">
  <p class="eyebrow">Areas of focus</p>
  <h2>What we <em>help with</em></h2>
  <p class="lede">Adults 18 and older come to the practice for many reasons. A few of the most common:</p>
  <ul class="chips">{chips}</ul>
</div></section>

<section class="band steps"><div class="wrap">
  <div class="head center"><p class="eyebrow">How it works</p><h2>Getting <em>started</em></h2></div>
  <ol>
    <li><p class="num">01.</p><h3>Send an inquiry</h3><p>Tell us briefly what you are looking for. No sensitive details needed yet.</p></li>
    <li><p class="num">02.</p><h3>We reply within one business day</h3><p>To answer questions, check your insurance and find a time.</p></li>
    <li><p class="num">03.</p><h3>Your first visit</h3><p>A 60-minute consultation, in person or by video.</p></li>
    <li><p class="num">04.</p><h3>A plan of care</h3><p>You leave knowing what we recommend, and why.</p></li>
  </ol>
</div></section>

<section class="band blushband"><div class="wrap feature">
  <div class="fimg"><img src="assets/office.jpg" alt="Victoria von Berg in her Fifth Avenue office" width="1400" height="933" loading="lazy"></div>
  <div class="fcard">
    <p class="eyebrow">Visit the office</p>
    <h2>Visit the <em>office</em></h2>
    <p class="addr">{ADDR1}<br>{ADDR2}</p>
    <p>On Fifth Avenue between the Flatiron District and NoMad, near the 28th Street R/W and 6 trains.</p>
    <p><a class="link" href="{MAPS}" rel="noopener">Get directions</a></p>
  </div>
</div>
<div class="wrap narrow center ins">
  <p class="eyebrow">Simple, transparent</p>
  <h2>Insurance &amp; <em>payment</em></h2>
  <p>We work with insurance and accept FSA and HSA cards. For out-of-network plans we provide superbills for reimbursement, and we are glad to help you check your benefits before your first visit.</p>
  <p><a class="link" href="insurance.html">Insurance &amp; fees</a></p>
</div></section>
{cta()}
"""
page("index.html", "Victoria von Berg · Mental Health Care in New York",
     "Licensed psychotherapist trained at Columbia University in New York City. Comprehensive diagnostic evaluations, including ADHD, adult autism, ESA and leave evaluations; psychotherapy; holistic integrative therapy.",
     home)

# ---------------- ABOUT ----------------
about = f"""
<section class="hero about"><div class="wrap grid">
  <div class="photos single">
    <span class="blush" aria-hidden="true"></span>
    <img class="main" src="assets/victoria-von-berg.jpg" alt="Portrait of Victoria von Berg" width="1000" height="1500">
  </div>
  <div class="copy">
    <p class="eyebrow">About</p>
    <h1>Victoria <em>von Berg</em></h1>
    <p class="role big">Founder &amp; CEO · Licensed Psychotherapist</p>
    <p class="lede">Victoria is a licensed psychotherapist trained at Columbia University in New York City, and the founder of a boutique mental health practice on Fifth Avenue. She sees adults in person in Manhattan and by telehealth across New York State.</p>
  </div>
</div></section>
{ticker()}

<section class="band"><div class="wrap prose">
  <h2>Training &amp; credentials</h2>
  <p>Victoria earned her Master of Social Work in Advanced Clinical Practice at Columbia University School of Social Work in New York City, where her training focused on clinical assessment and psychotherapy with adults. She is licensed to practice in New York State.</p>

  <h2>Philosophy of care</h2>
  <p>Victoria approaches mental health the way a good primary care physician approaches the body: by getting to know the whole person, over time. She begins with a careful assessment, because the right help depends on an accurate understanding of what is going on.</p>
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
{cta("Schedule a <em>consultation</em>", f"Call {PHONE} or send a short inquiry. Victoria sees clients in person on Fifth Avenue and by telehealth across New York State.")}
"""
page("about.html", "About Victoria von Berg · Licensed Psychotherapist, NYC",
     "Victoria von Berg, founder and CEO, licensed psychotherapist trained at Columbia University in New York City.", about)

# ---------------- SERVICES ----------------
blocks = ""
for i, (sid, name, lead, bullets, who) in enumerate(SERVICES):
    lis = "".join(f"<li>{b}</li>" for b in bullets)
    blocks += f"""<article class="svc" id="{sid}">
  <p class="num">0{i + 1}.</p>
  <h2>{name}</h2>
  <div class="two">
    <div><p class="lede">{lead}</p><p><strong>Who is this for?</strong> {who}</p></div>
    <ul>{lis}</ul>
  </div>
</article>"""
services = f"""
<section class="band intro center"><div class="wrap narrow">
  <p class="eyebrow">Services</p>
  <h1>Care that starts with <em>understanding</em></h1>
  <span class="rule" aria-hidden="true"></span>
  <p class="lede">Every new client begins with a consultation. From there, we recommend the kind of care that fits: ongoing therapy, an in-depth evaluation, or a referral to the right specialist.</p>
</div></section>
<section class="band"><div class="wrap">{blocks}</div></section>
<section class="band blushband"><div class="wrap narrow center">
  <p class="eyebrow">Areas of focus</p>
  <h2>What we <em>help with</em></h2>
  <p class="lede">The practice sees adults 18 and older. If what you're facing isn't listed, ask: if we're not the right fit, we'll help you find who is.</p>
  <ul class="chips">{chips}</ul>
</div></section>
<section class="band"><div class="wrap prose">
  <p class="eyebrow">Your first visit</p>
  <h2>What to expect at your <em>first visit</em></h2>
  <p>Your consultation lasts about 60 minutes. Victoria will ask about what brings you in, your history, your health and the people in your life, and what you'd like to be different. You are welcome to bring notes, prior records or questions.</p>
  <p>By the end, you will have a clear recommendation for next steps. There is no obligation to continue.</p>
  <p class="note">Guidance on supplements, herbs and lifestyle is part of an integrative psychotherapy approach and is coordinated with your physician. It does not replace medical care.</p>
  <p class="note">Psychotherapists do not prescribe medication. When medication may help, Victoria offers referrals to trusted psychiatric providers for medication management and coordinates with them and your primary care physician.</p>
</div></section>
{cta()}
"""
page("services.html", "Services · Victoria von Berg Mental Health Care",
     "Initial consultation, psychotherapy, holistic integrative therapy, and comprehensive evaluations including ADHD, adult autism, ESA, MHLA and disability leave, in New York.", services)

# ---------------- INSURANCE ----------------
FAQ = [
    ("Do you take my insurance?", "Please send us the name of your plan when you reach out. We'll confirm whether we are in network, or explain your out-of-network options, before your first visit."),
    ("What if you're out of network?", "Many plans reimburse part of the cost of out-of-network therapy. We provide a monthly superbill you can submit for reimbursement."),
    ("Can I use my FSA or HSA?", "Yes. Psychotherapy is generally an eligible expense, and FSA and HSA cards are accepted."),
    ("Do you offer telehealth?", "Yes, by secure video for clients located in New York State at the time of the session."),
    ("Do you provide ESA letters or leave documentation?", "Documentation is provided only after a clinical evaluation, and only when it is clinically appropriate. The evaluation comes first; a letter is never guaranteed."),
    ("Do you prescribe medication?", "No. Psychotherapists do not prescribe, but Victoria offers referrals to trusted psychiatric providers for medication management and coordinates your care with them and your physician."),
    ("Who do you see?", "Adults 18 and older, individually."),
    ("What if I'm in crisis?", "This practice does not provide emergency services. If you are in crisis, call or text 988, call 911, or go to the nearest emergency room."),
]
faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
insurance = f"""
<section class="band intro center"><div class="wrap narrow">
  <p class="eyebrow">Insurance &amp; fees</p>
  <h1>Clear answers about cost, <em>before you begin</em></h1>
  <span class="rule" aria-hidden="true"></span>
  <p class="lede">We'll help you understand your coverage and costs up front, so nothing about your care is a surprise.</p>
</div></section>
<section class="band"><div class="wrap fees">
  <div><h2>Insurance</h2><p>We work with insurance. Send us your plan name and we'll verify your benefits before your first appointment.</p></div>
  <div><h2>Out of network</h2><p>If we are out of network for your plan, we provide superbills you can submit for partial reimbursement.</p></div>
  <div><h2>FSA &amp; HSA</h2><p>FSA and HSA cards are accepted for psychotherapy services.</p></div>
  <div><h2>Self-pay</h2><p>Self-pay fees are shared when you inquire. You have the right to a Good Faith Estimate of expected charges before care begins.</p></div>
  <div><h2>Cancellations</h2><p>Please give at least 24 hours' notice to cancel or reschedule, so the time can be offered to someone else.</p></div>
</div></section>
<section class="band blushband" id="faq"><div class="wrap narrow">
  <div class="head center"><p class="eyebrow">FAQ</p><h2>Frequently asked <em>questions</em></h2></div>
  <div class="faq">{faq}</div>
</div></section>
{cta("Questions about <em>coverage?</em>", "Send your plan name with your inquiry and we'll check your benefits for you.")}
"""
page("insurance.html", "Insurance & Fees · Victoria von Berg Mental Health Care",
     "Insurance, out-of-network superbills, FSA and HSA, and frequently asked questions.", insurance)

# ---------------- CONTACT ----------------
contact = f"""
<section class="band intro center"><div class="wrap narrow">
  <p class="eyebrow">Contact</p>
  <h1>Request an <em>appointment</em></h1>
  <span class="rule" aria-hidden="true"></span>
  <p class="lede">Send a short note and we'll reply within one business day. Please don't include detailed health information here; we'll talk about that privately.</p>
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
    <label class="check"><input type="checkbox" name="adult" required> I am 18 or older and I understand this form is not for emergencies.</label>
    <button class="btn" type="submit">Send inquiry</button>
    <p class="status" role="status" aria-live="polite"></p>
  </form>
  <aside>
    <img class="office" src="assets/office.jpg" alt="Victoria von Berg in her Fifth Avenue office" width="1400" height="933">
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
page("contact.html", "Contact · Victoria von Berg Mental Health Care",
     "Request an appointment with Victoria von Berg, licensed psychotherapist on Fifth Avenue, New York.", contact)

(OUT / "main.js").write_text(f"""{{
const b=document.querySelector('.menu'),n=document.getElementById('nav');
if(b)b.addEventListener('click',()=>{{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)}});
const f=document.getElementById('inquiry');
if(f)f.addEventListener('submit',e=>{{
  e.preventDefault();
  const s=f.querySelector('.status');
  if(!f.fullname.value.trim()||!f.email.checkValidity()||!f.email.value||!f.adult.checked){{s.textContent='Please add your name, a valid email, and confirm the checkbox.';return}}
  const d=new FormData(f),body=['Name: '+d.get('fullname'),'Email: '+d.get('email'),'Phone: '+(d.get('phone')||''),'Format: '+d.get('format'),'Insurance: '+(d.get('insurance')||''),'',d.get('message')||''].join('\\n');
  location.href='mailto:{EMAIL}?subject='+encodeURIComponent('New client inquiry: '+d.get('fullname'))+'&body='+encodeURIComponent(body);
  s.textContent='Your email app should open with the message ready to send. If it does not, write to {EMAIL} or call {PHONE}.';
}});
}}""")
print("built", sorted(p.name for p in OUT.iterdir()))
