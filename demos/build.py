"""Build mobile-first demo sites from verified prospect facts.

Rule: only facts found in public listings go in plain text. Anything unknown
is wrapped as a yellow placeholder via ph("...") so it is never mistaken for
a claim. Run:  python3 demos/build.py
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent


def ph(label):
    return f'<span class="ph">{escape(label)}</span>'


PROSPECTS = [
    {
        "slug": "patels-mowing",
        "name": "Patel's Mowing", "logo": ("Patel's", "Mowing"),
        "place": "Glen Huntly · Melbourne",
        "title": "Lawn Mowing in Glen Huntly",
        "headline": "A neat, healthy lawn without the weekend chore.",
        "lead": "Local lawn mowing for homes in Glen Huntly and nearby suburbs. "
                "Tell us about your lawn and we'll get back to you with a quote.",
        "services": [
            ("Lawn mowing", "Your lawn trimmed evenly and left neat, tidy and healthy."),
            (f"One-off or regular visits {ph('confirm')}", "Book a single mow before an event or a sale, or set up a regular visit."),
            (f"Other services {ph('owner to add')}", "Edging, clippings removal, garden tidy-ups: whatever the owner actually offers."),
        ],
        "area": f"Based in Glen Huntly. Nearby suburbs: {ph('owner to confirm list')}",
        "hours": None,
        "pay": ["Cash", "Cheque", "Direct deposit"],
        "footer": "Glen Huntly VIC · Est. 2022",
        "form_extra": ("How often?", ["One-off", "Regular", "Not sure yet"]),
        "theme": ("#1f6b3a", "#174f2b", "#c8e6a0"),
    },
    {
        "slug": "local-lawn-man",
        "name": "The Local Lawn Man", "logo": ("The Local", "Lawn Man"),
        "place": "Melbourne",
        "title": "Lawn, Garden & Cleaning Services in Melbourne",
        "headline": "Your home's outside, sorted. One call does it all.",
        "lead": "Lawn mowing, gardening, pressure cleaning and clean-ups, "
                "one-off or ongoing, to keep your home's exterior well maintained.",
        "services": [
            ("Lawn mowing", "Regular or one-off mows to keep the yard tidy."),
            ("Lawn care", "Looking after your lawn so it stays healthy between mows."),
            ("Gardening", "Garden beds and greenery kept in order."),
            ("High-pressure cleaning", "Driveways, paths and outdoor surfaces cleaned up."),
            ("Yard clean-ups", "Overgrown or messy yards brought back under control."),
            ("End-of-lease house cleaning", "Get the property ready for handover."),
        ],
        "area": f"Melbourne, VIC. Suburbs covered: {ph('owner to confirm list')}",
        "hours": ph("opening hours from listing"),
        "pay": None,
        "footer": "Melbourne VIC",
        "form_extra": ("Service needed", ["Lawn mowing / lawn care", "Gardening", "High-pressure cleaning",
                                          "Yard clean-up", "End-of-lease cleaning", "Several of these"]),
        "social": "Facebook",
        "theme": ("#2e6b2a", "#1f4d1d", "#d4eeb0"),
    },
    {
        "slug": "mr-evershine",
        "name": "Mr.Evershine Lawn Mowing & Gardening", "logo": ("Mr.", "Evershine"),
        "place": "Lawn Mowing & Gardening · Melbourne",
        "title": "Lawn Mowing & Gardening in Melbourne",
        "headline": "Lawns and gardens that look their best.",
        "lead": "Lawn mowing and gardening from the CBD fringe to the western suburbs, "
                "with evening hours that suit your schedule.",
        "services": [
            ("Lawn mowing", "Lawns cut and kept tidy."),
            ("Gardening", "Garden maintenance to keep your outdoor space in shape."),
            (f"More services {ph('owner to add')}", "List anything else offered, e.g. hedging or green-waste removal."),
        ],
        "area": "Southbank · Carlton · Fitzroy · Docklands · Point Cook · Hoppers Crossing",
        "hours": "Tuesday – Friday, 9:00am – 9:00pm",
        "pay": ["Cash", "Direct deposit"],
        "footer": "Melbourne VIC",
        "form_extra": ("Service needed", ["Lawn mowing", "Gardening", "Both"]),
        "theme": ("#0f6b5c", "#0a4d42", "#bfeee3"),
    },
    {
        "slug": "melbourne-grass-services",
        "name": "Melbourne Grass Services", "logo": ("Melbourne", "Grass Services"),
        "place": "Thomastown · Melbourne",
        "title": "Lawn Care, Gutter & Window Cleaning in Thomastown",
        "headline": "Lawns, gutters and windows taken care of.",
        "lead": "Lawn care, gutter cleaning and window cleaning from your local "
                "Thomastown team. One booking for the jobs you keep putting off.",
        "services": [
            ("Lawn care", "Mowing and lawn upkeep to keep your yard looking good."),
            ("Gutter cleaning", "Leaves and debris cleared so water can flow freely."),
            ("Window cleaning", "Clean glass for a brighter home."),
        ],
        "area": f"Based in Thomastown, VIC. Suburbs covered: {ph('owner to confirm list')}",
        "hours": None,
        "pay": None,
        "footer": "Thomastown VIC",
        "form_extra": ("Service needed", ["Lawn care", "Gutter cleaning", "Window cleaning", "More than one"]),
        "social": "Instagram & Facebook",
        "theme": ("#3b7d23", "#2a5a19", "#d9f2b8"),
    },
    {
        "slug": "mr-mobile-auto-mechanic",
        "name": "Mr Mobile Auto Mechanic", "logo": ("Mr Mobile", "Auto Mechanic"),
        "place": "Mobile mechanic · Northern & central Melbourne",
        "title": "Mobile Mechanic, Northern & Central Melbourne",
        "headline": "We come to you. Car servicing and repairs at your home or work.",
        "lead": "A mobile mechanic service across northern and central Melbourne. "
                "Skip the workshop drop-off and book a service where your car already is.",
        "services": [
            ("Servicing", "Regular car servicing without leaving home."),
            ("Brakes", "Brake inspections and repairs."),
            ("Clutch", "Clutch repairs."),
            ("Suspension & steering", "Suspension and steering repairs."),
            ("Air conditioning", "Car air-con repairs."),
            ("Auto electrical", "Auto electrical diagnosis and repair."),
        ],
        "area": f"Northern and central Melbourne. Suburbs covered: {ph('owner to confirm list')}",
        "hours": None,
        "pay": None,
        "footer": "Melbourne VIC · Est. 2019",
        "form_extra": ("What does the car need?", ["Service", "Brakes", "Clutch", "Suspension / steering",
                                                   "Air conditioning", "Auto electrical", "Not sure"]),
        "car": True,
        "theme": ("#1d3557", "#14253d", "#ffb36b"),
    },
]

CSS = """
:root{--green:%s;--green-d:%s;--lime:%s;--ink:#1b1f1c;--muted:#5b6560;--bg:#f7f9f5;--card:#fff;--r:14px}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:var(--bg);line-height:1.55;padding-bottom:84px}
.draft{background:#fff3c4;color:#6b5200;font-size:13px;text-align:center;padding:8px 12px}
header{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:14px 20px;background:var(--card);border-bottom:1px solid #e4e9e1;position:sticky;top:0;z-index:5}
.logo{font-weight:800;font-size:19px;color:var(--green);letter-spacing:-.3px;line-height:1.2}
.logo span{color:var(--ink)}
header a.call-sm{background:var(--green);color:#fff;text-decoration:none;font-weight:600;font-size:14px;padding:8px 14px;border-radius:999px;white-space:nowrap}
.hero{background:linear-gradient(160deg,var(--green) 0%%,var(--green-d) 100%%);color:#fff;padding:48px 20px 56px}
.hero p.eyebrow{color:var(--lime);font-weight:600;font-size:14px;text-transform:uppercase;letter-spacing:1px;margin-bottom:10px}
.hero h1{font-size:34px;line-height:1.15;letter-spacing:-.5px;margin-bottom:14px}
.hero p.lead{font-size:17px;opacity:.92;max-width:34em;margin-bottom:26px}
.btns{display:flex;flex-wrap:wrap;gap:12px}
.btn{display:inline-block;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:12px;font-size:16px}
.btn-primary{background:#fff;color:var(--green)}
.btn-ghost{border:2px solid rgba(255,255,255,.6);color:#fff}
section{padding:44px 20px;max-width:960px;margin:0 auto}
h2{font-size:26px;letter-spacing:-.3px;margin-bottom:8px}
.sub{color:var(--muted);margin-bottom:24px}
.grid{display:grid;gap:14px;grid-template-columns:1fr}
.card{background:var(--card);border-radius:var(--r);padding:20px;border:1px solid #e4e9e1}
.card h3{font-size:18px;margin-bottom:6px}
.card p{color:var(--muted);font-size:15px}
.ph{background:#fff3c4;color:#6b5200;font-size:12px;padding:2px 6px;border-radius:6px;font-weight:600}
.steps{counter-reset:s;list-style:none}
.steps li{counter-increment:s;padding:14px 0 14px 52px;position:relative;border-bottom:1px solid #e4e9e1}
.steps li::before{content:counter(s);position:absolute;left:0;top:12px;width:36px;height:36px;border-radius:50%%;background:var(--lime);color:var(--green-d);font-weight:800;display:grid;place-items:center}
.pay{display:flex;flex-wrap:wrap;gap:10px}
.pay span{background:var(--card);border:1px solid #e4e9e1;border-radius:999px;padding:8px 16px;font-weight:600;font-size:15px}
h3.mini{font-size:20px;margin:28px 0 10px}
form{display:grid;gap:12px}
label{font-weight:600;font-size:14px}
input,textarea,select{width:100%%;padding:13px;border:1px solid #cfd8cb;border-radius:10px;font:inherit;font-size:16px;background:#fff}
textarea{min-height:100px}
button{background:var(--green);color:#fff;border:0;border-radius:12px;padding:15px;font:inherit;font-weight:700;font-size:16px}
footer{text-align:center;color:var(--muted);font-size:14px;padding:30px 20px}
.sticky{position:fixed;left:0;right:0;bottom:0;display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:12px;background:rgba(255,255,255,.96);border-top:1px solid #e4e9e1;backdrop-filter:blur(8px)}
.sticky a{text-align:center;text-decoration:none;font-weight:700;padding:13px;border-radius:12px}
.sticky .c{background:var(--green);color:#fff}.sticky .t{background:var(--lime);color:var(--green-d)}
@media(min-width:720px){.hero{padding:80px 40px}.hero h1{font-size:48px}.grid{grid-template-columns:repeat(3,1fr)}body{padding-bottom:0}.sticky{display:none}}
"""


def render(p):
    tel = "tel:0400000000"
    cards = "\n".join(f'    <div class="card"><h3>{t}</h3><p>{d}</p></div>' for t, d in p["services"])
    if p.get("car"):
        steps = ["<strong>Book.</strong> Call, text or use the form below.",
                 "<strong>Get a quote.</strong> Tell us your car and what it needs.",
                 "<strong>We come to you.</strong> The work is done at your home or workplace."]
    else:
        steps = ["<strong>Get in touch.</strong> Call, text or use the form below.",
                 "<strong>Get a quote.</strong> We'll talk through the job and agree on a price.",
                 "<strong>Job done.</strong> You get a tidy home and your weekend back."]
    steps_html = "\n".join(f"    <li>{s}</li>" for s in steps)
    extras = ""
    if p.get("hours"):
        extras += f'\n  <h3 class="mini">Hours</h3>\n  <p class="sub">{p["hours"]}</p>'
    pay = p["pay"]
    pay_html = ("".join(f"<span>{escape(x)}</span>" for x in pay) if pay
                else f"<span>{ph('owner to confirm payment methods')}</span>")
    extras += f'\n  <h3 class="mini">Payment</h3>\n  <div class="pay">{pay_html}</div>'
    if p.get("social"):
        extras += (f'\n  <h3 class="mini">Follow us</h3>\n  <p class="sub">{escape(p["social"])} '
                   f'{ph("links from their listing")}</p>')
    q, opts = p["form_extra"]
    options = "".join(f"<option>{escape(o)}</option>" for o in opts)
    car_field = ('\n    <div><label for="v">Car make, model &amp; year</label><input id="v" required></div>'
                 if p.get("car") else "")
    a, b = p["logo"]
    return f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(p["name"])} | {escape(p["title"])}</title>
<meta name="description" content="{escape(p["lead"])}">
<style>{CSS % p["theme"]}</style>
</head>
<body>
<div class="draft">DRAFT CONCEPT for {escape(p["name"])}. Not a live site. Yellow items need the owner's details.</div>

<header>
  <div class="logo">{escape(a)} <span>{escape(b)}</span></div>
  <a class="call-sm" href="{tel}">Call now</a>
</header>

<div class="hero">
  <p class="eyebrow">{escape(p["place"])}</p>
  <h1>{escape(p["headline"])}</h1>
  <p class="lead">{escape(p["lead"])}</p>
  <div class="btns">
    <a class="btn btn-primary" href="#quote">Get a free quote</a>
    <a class="btn btn-ghost" href="{tel}">Call {ph("phone")}</a>
  </div>
</div>

<section>
  <h2>What we do</h2>
  <p class="sub">Services listed by {escape(p["name"])}.</p>
  <div class="grid">
{cards}
  </div>
</section>

<section>
  <h2>How it works</h2>
  <ol class="steps">
{steps_html}
  </ol>
</section>

<section>
  <h2>Service area</h2>
  <p class="sub">{p["area"]}</p>{extras}
</section>

<section id="quote">
  <h2>Get a free quote</h2>
  <p class="sub">Send your details and we'll be in touch.</p>
  <form onsubmit="event.preventDefault();alert('Demo only: in the live site this sends to the owner\\'s email.');">
    <div><label for="n">Your name</label><input id="n" required></div>
    <div><label for="p">Phone</label><input id="p" type="tel" required></div>
    <div><label for="s">Suburb</label><input id="s" required></div>{car_field}
    <div><label for="f">{escape(q)}</label><select id="f">{options}</select></div>
    <div><label for="m">Details (optional)</label><textarea id="m"></textarea></div>
    <button type="submit">Request my quote</button>
  </form>
</section>

<footer>
  <strong>{escape(p["name"])}</strong> · {escape(p["footer"])}<br>
  ABN {ph("owner's ABN")}
</footer>

<div class="sticky">
  <a class="c" href="{tel}">📞 Call</a>
  <a class="t" href="sms:0400000000">💬 Text</a>
</div>
</body>
</html>
"""


if __name__ == "__main__":
    for p in PROSPECTS:
        out = ROOT / p["slug"] / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(render(p), encoding="utf-8")
        print("built", out.relative_to(ROOT.parent))
