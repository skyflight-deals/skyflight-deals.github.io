#!/usr/bin/env python3
"""Static site generator for Sky Flight Deals (flight affiliate site).
Usage: python3 build.py https://skyflight-deals.github.io
Outputs everything into ./site
"""
import json, os, sys, shutil, html, datetime

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://skyflight-deals.github.io").rstrip("/")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
SITE = "Sky Flight Deals"
TODAY = datetime.date.today().isoformat()
YEAR = datetime.date.today().year

AIRPORTS = {
    "DXB": ("Dubai", "Dubai International Airport", "UAE"),
    "SHJ": ("Sharjah", "Sharjah International Airport", "UAE"),
    "AUH": ("Abu Dhabi", "Zayed International Airport", "UAE"),
    "LHE": ("Lahore", "Allama Iqbal International Airport", "Pakistan"),
    "KHI": ("Karachi", "Jinnah International Airport", "Pakistan"),
    "ISB": ("Islamabad", "Islamabad International Airport", "Pakistan"),
    "PEW": ("Peshawar", "Bacha Khan International Airport", "Pakistan"),
    "MUX": ("Multan", "Multan International Airport", "Pakistan"),
    "SKT": ("Sialkot", "Sialkot International Airport", "Pakistan"),
    "JED": ("Jeddah", "King Abdulaziz International Airport", "Saudi Arabia"),
    "LHR": ("London", "London Heathrow Airport", "UK"),
    "MAN": ("Manchester", "Manchester Airport", "UK"),
    "KUL": ("Kuala Lumpur", "Kuala Lumpur International Airport", "Malaysia"),
    "IST": ("Istanbul", "Istanbul Airport", "Türkiye"),
    "DOH": ("Doha", "Hamad International Airport", "Qatar"),
    "BKK": ("Bangkok", "Suvarnabhumi Airport", "Thailand"),
    "RUH": ("Riyadh", "King Khalid International Airport", "Saudi Arabia"),
}

GULF_PK = "Emirates, flydubai, PIA and Airblue"
# (from, to, approx flight time, airlines that have served the route, angle/notes)
ROUTES = [
    ("DXB", "LHE", "about 3 hours", GULF_PK + ", plus Serene Air", "One of the busiest routes between the UAE and Pakistan, with several daily departures."),
    ("DXB", "KHI", "about 2 hours 10 minutes", GULF_PK, "The shortest hop from Dubai to Pakistan, so fares can drop low on mid-week flights."),
    ("DXB", "ISB", "about 3 hours", GULF_PK, "Popular with travellers heading to Islamabad, Rawalpindi and northern Pakistan."),
    ("DXB", "PEW", "about 2 hours 50 minutes", "flydubai and PIA", "A key route for families travelling to Khyber Pakhtunkhwa."),
    ("DXB", "MUX", "about 2 hours 40 minutes", "flydubai and PIA", "A direct link to southern Punjab, often cheaper than flying via Lahore."),
    ("DXB", "SKT", "about 3 hours", "flydubai and PIA", "Handy for Sialkot, Gujranwala and Gujrat, and avoids the drive from Lahore."),
    ("SHJ", "LHE", "about 3 hours", "Air Arabia and PIA", "Sharjah is often the budget alternative to Dubai for Lahore flights."),
    ("SHJ", "KHI", "about 2 hours 10 minutes", "Air Arabia and PIA", "Low-cost carriers make this one of the cheapest UAE–Pakistan routes."),
    ("SHJ", "PEW", "about 3 hours", "Air Arabia and PIA", "A well-used budget route for travel to Peshawar."),
    ("AUH", "ISB", "about 3 hours 10 minutes", "Etihad, Air Arabia Abu Dhabi and PIA", "A good option if you live in Abu Dhabi or Al Ain."),
    ("AUH", "LHE", "about 3 hours", "Etihad, Air Arabia Abu Dhabi and PIA", "Saves the drive to Dubai for Abu Dhabi residents."),
    ("LHE", "JED", "about 4 hours 40 minutes", "PIA, Saudia, Airblue and flynas", "A main route for Umrah travellers from Punjab."),
    ("KHI", "JED", "about 4 hours", "PIA, Saudia, Airblue and flynas", "Busy year-round with Umrah pilgrims from Sindh."),
    ("ISB", "JED", "about 5 hours", "PIA, Saudia, Airblue and flynas", "Umrah and work travel from the capital region."),
    ("DXB", "LHR", "about 7 hours 30 minutes", "Emirates, British Airways and Virgin Atlantic", "Many daily non-stop flights; prices vary a lot by day of the week."),
    ("DXB", "MAN", "about 7 hours 45 minutes", "Emirates", "Non-stop to the North of England, popular with families and students."),
    ("DXB", "KUL", "about 7 hours", "Emirates and Malaysia Airlines", "A gateway to Malaysia and onward Southeast Asia trips."),
    ("DXB", "IST", "about 5 hours", "Emirates, Turkish Airlines, flydubai and Pegasus", "Plenty of competition keeps Istanbul fares attractive."),
    ("DXB", "BKK", "about 6 hours", "Emirates and Thai Airways", "A favourite holiday route from the UAE."),
    ("LHE", "DXB", "about 3 hours", GULF_PK, "The return leg for Lahore travellers heading back to the UAE."),
    ("DOH", "LHE", "about 3 hours 30 minutes", "Qatar Airways and PIA", "A key route for Pakistanis working in Qatar, with non-stop flights most days of the week."),
    ("RUH", "ISB", "about 4 hours 30 minutes", "Saudia, flynas, PIA and Airblue", "A busy route for workers and families travelling between Riyadh and the Islamabad and Rawalpindi area."),
]

GUIDES = [
    {
        "slug": "cheapest-time-to-fly-dubai-to-pakistan",
        "title": "Cheapest Time to Fly from Dubai to Pakistan",
        "desc": "When UAE–Pakistan fares are lowest, which days to fly, and how far ahead to book flights to Lahore, Karachi, Islamabad and Peshawar.",
        "body": """
<p>Fares between the UAE and Pakistan move with the calendar more than almost any other route. If you can be flexible, you can often pay far less for the same seat.</p>
<h2>Avoid the big peaks</h2>
<p>Prices climb sharply in the weeks before Eid ul-Fitr and Eid ul-Adha, during UAE school holidays (summer and the winter break) and around Christmas and New Year. If your trip is for a family event, book as early as you can.</p>
<h2>Best days of the week</h2>
<p>Tuesday, Wednesday and Saturday departures are often cheaper than Thursday, Friday and Sunday, when most expat workers travel. Use the price calendar on our search page to compare a whole month at once.</p>
<h2>How far ahead to book</h2>
<ul><li><strong>Normal dates:</strong> 3 to 6 weeks ahead usually gives good prices.</li>
<li><strong>Eid and school holidays:</strong> 2 to 3 months ahead.</li>
<li><strong>Last minute:</strong> try Sharjah or Abu Dhabi as well as Dubai.</li></ul>
<h2>Compare all three UAE airports</h2>
<p>Low-cost airlines fly from Sharjah and Abu Dhabi, so it is worth searching DXB, SHJ and AUH. Read our <a href="sharjah-vs-dubai-airport.html">Sharjah vs Dubai airport guide</a> to weigh the travel time against the saving.</p>
<h2>Watch the baggage</h2>
<p>Many Pakistan-bound travellers carry gifts and heavy bags. A cheaper fare with no checked bag can end up costing more once you add luggage, so compare the total price.</p>
""",
        "faq": [
            ("Which month is cheapest to fly from Dubai to Pakistan?", "Months without Eid or school holidays are usually cheapest. Exact months change each year because Eid follows the lunar calendar, so check the price calendar."),
            ("Is it cheaper to fly from Sharjah to Pakistan?", "Often yes, because low-cost airlines operate from Sharjah. Always compare the total price including bags."),
        ],
    },
    {
        "slug": "umrah-flights-from-pakistan",
        "title": "Umrah Flights from Pakistan: How to Find Cheaper Tickets",
        "desc": "Practical tips for booking cheaper Umrah flights from Lahore, Karachi and Islamabad to Jeddah and Madinah.",
        "body": """
<p>Flights are one of the biggest costs of an Umrah trip. A little planning can make a real difference to the total.</p>
<h2>Jeddah or Madinah?</h2>
<p>Most flights from Pakistan land in Jeddah, which has the most choice and usually the lowest prices. Flying into Madinah can save a road journey if you plan to visit Madinah first, so compare both.</p>
<h2>When prices are highest</h2>
<p>Ramadan, especially the last ten days, is the most expensive time. School holidays in Pakistan also push prices up. Outside these periods, fares are usually much lower.</p>
<h2>Booking tips</h2>
<ul><li>Search Lahore, Karachi and Islamabad if you can travel from more than one city.</li>
<li>Check the zamzam water and baggage allowance before you book.</li>
<li>Make sure your visa and any package rules match your flight dates before you pay.</li>
<li>Book with a well-known airline or agency, and keep your booking reference safe.</li></ul>
<p>Start with our route pages: <a href="../flights/lhe-to-jed.html">Lahore to Jeddah</a>, <a href="../flights/khi-to-jed.html">Karachi to Jeddah</a> and <a href="../flights/isb-to-jed.html">Islamabad to Jeddah</a>.</p>
""",
        "faq": [
            ("How early should I book Umrah flights?", "For Ramadan, book several months ahead. For other months, 4 to 8 weeks ahead is usually enough."),
            ("Do airlines carry zamzam water?", "Many airlines serving Saudi Arabia allow zamzam water on return flights under their own rules. Check with the airline when you book."),
        ],
    },
    {
        "slug": "how-to-find-cheap-flights",
        "title": "How to Find Cheap Flights: 10 Tips That Actually Work",
        "desc": "Simple, proven ways to pay less for flights: flexible dates, nearby airports, baggage rules, and booking at the right time.",
        "body": """
<p>There is no secret trick that makes every flight cheap, but these habits save money again and again.</p>
<ol>
<li><strong>Be flexible by a day or two.</strong> Moving your trip slightly can cut the fare.</li>
<li><strong>Use a price calendar</strong> to see a whole month of prices at once.</li>
<li><strong>Search nearby airports.</strong> Sharjah or Abu Dhabi instead of Dubai, Sialkot instead of Lahore.</li>
<li><strong>Compare one-way tickets.</strong> Two one-ways on different airlines can beat a return.</li>
<li><strong>Fly mid-week</strong> when business and weekend travellers are fewer.</li>
<li><strong>Book at the right time:</strong> not too early, not too late. For most short routes, 3 to 8 weeks ahead works well.</li>
<li><strong>Check the total price,</strong> including bags, seats and payment fees.</li>
<li><strong>Read the fare rules</strong> on changes and refunds before you pay.</li>
<li><strong>Avoid holiday peaks</strong> such as Eid, Christmas and school holidays where you can.</li>
<li><strong>Set your plan early</strong> for big family trips, when seats sell out first.</li>
</ol>
<p>Ready to search? Go to the <a href="../index.html">flight search</a>.</p>
""",
        "faq": [
            ("Does searching flights many times raise the price?", "There is no strong evidence that ordinary searching raises prices. Fares change because seats sell and airlines adjust prices."),
        ],
    },
    {
        "slug": "sharjah-vs-dubai-airport",
        "title": "Sharjah vs Dubai Airport: Which Should You Fly From?",
        "desc": "Compare Sharjah (SHJ) and Dubai (DXB) airports for price, airlines, location and convenience before booking your flight.",
        "body": """
<p>Living in Dubai or the Northern Emirates gives you a choice of two major airports. Here is how to decide.</p>
<h2>Dubai International (DXB)</h2>
<p>The home of Emirates and flydubai, with the widest choice of routes and times. Full-service fares usually include checked baggage.</p>
<h2>Sharjah International (SHJ)</h2>
<p>The base of Air Arabia, a low-cost airline. Fares are often lower, but bags and meals may cost extra. It can be quicker to reach if you live in Sharjah, Ajman or the northern parts of Dubai.</p>
<h2>How to choose</h2>
<ul><li>Compare the <strong>total price</strong> including bags.</li>
<li>Add the <strong>cost and time</strong> of getting to each airport.</li>
<li>Check <strong>flight times</strong>: a cheaper night flight may not suit a family.</li></ul>
<p>Our search covers both airports, so you can compare them in one go.</p>
""",
        "faq": [
            ("Is Sharjah airport cheaper than Dubai?", "Often, because of low-cost airlines, but not always. Compare the total price including baggage."),
        ],
    },
    {
        "slug": "flight-baggage-tips",
        "title": "Flight Baggage Tips: Avoid Extra Fees at the Airport",
        "desc": "How to check baggage allowance, avoid excess baggage charges, and pack smarter for flights from the UAE and Pakistan.",
        "body": """
<p>Excess baggage charges at the airport can wipe out the savings from a cheap ticket. A few checks before you fly avoid nasty surprises.</p>
<h2>Check your allowance before booking</h2>
<p>Allowances differ by airline and fare type. Low-cost fares may include only a small cabin bag. Look at the fare details before you pay.</p>
<h2>Add bags online, not at the airport</h2>
<p>Most airlines charge less for extra baggage bought online in advance than at the check-in desk.</p>
<h2>Weigh your bags at home</h2>
<p>A simple luggage scale is cheap and can save you money and stress at check-in.</p>
<h2>Know the rules for special items</h2>
<p>Liquids, power banks, food items and zamzam water have their own rules. Check the airline's website before you pack.</p>
""",
        "faq": [
            ("Is it cheaper to buy extra baggage online?", "With most airlines, yes. Airport rates for excess baggage are usually higher."),
        ],
    },
    {
        "slug": "flying-with-kids-uae-to-pakistan",
        "title": "Flying with Kids from the UAE to Pakistan: A Practical Guide",
        "desc": "Practical tips for families flying from Dubai, Sharjah or Abu Dhabi to Pakistan with babies and children: booking, seats, packing, airport time and arrival.",
        "body": """
<p>For many families in the UAE, the trip home to Pakistan is the highlight of the year. It is also the trip most likely to involve tired children, heavy bags and long queues. The flight itself is short, but a little planning makes the whole day much calmer for everyone.</p>
<h2>Choose flight times that suit your children</h2>
<p>Flights between the UAE and Pakistan run around the clock, so you usually have a choice of departure times. Toddlers often sleep well on late-evening flights, while a mid-morning departure can suit older children who get cranky when woken early. Think about the whole journey, including the drive to the airport and the trip from the arrival airport to your family's home, not just the time in the air.</p>
<p>Direct flights are almost always easier with children than connections, even if a one-stop fare looks slightly cheaper. Busy routes such as <a href="../flights/dxb-to-lhe.html">Dubai to Lahore</a> and <a href="../flights/dxb-to-isb.html">Dubai to Islamabad</a> have several non-stop options a day, which gives you more choice of timing.</p>
<h2>Book early for school holidays and Eid</h2>
<p>Families tend to travel at the same time: summer, the winter break and the Eid holidays. Seats on the most convenient flights go first, and prices usually rise as the dates approach. If your dates are fixed by the school calendar, set a price alert and book as soon as you see a fare you are happy with. Our guide to the <a href="cheapest-time-to-fly-dubai-to-pakistan.html">cheapest time to fly from Dubai to Pakistan</a> explains which periods to watch.</p>
<h2>Check the rules for babies before you book</h2>
<p>Airlines have their own policies for infants, including the minimum age to fly, whether a baby travels on your lap or needs a seat, how many infants one adult can travel with, and what baby equipment is carried free. These differ between airlines and fare types, so read the airline's family travel page and the fare conditions before paying. If you want a bassinet seat, request it as early as possible, as numbers are limited and they are usually allocated on a first-come basis.</p>
<h2>Keep everyone's documents in order</h2>
<p>Every child needs their own valid passport, and some families also need to carry supporting papers such as visit visas, residence details or identity documents for the destination country. Requirements can change, so check them with the airline and the relevant authorities well before your trip rather than relying on what worked last year. Keep all passports together in one zipped pouch in your hand luggage.</p>
<h2>Pack a smart cabin bag</h2>
<ul>
<li><strong>Snacks and drinks:</strong> enough for delays, not just the flight time.</li>
<li><strong>A change of clothes:</strong> for each young child, and a spare top for you.</li>
<li><strong>Nappies, wipes and a small changing mat:</strong> pack more than you think you need.</li>
<li><strong>Entertainment:</strong> a charged tablet with downloaded shows, headphones sized for children, and one or two new small toys.</li>
<li><strong>Medicines:</strong> any regular medicines in their original packaging, kept in hand luggage.</li>
</ul>
<p>Families heading home often carry gifts, which makes checked baggage heavy. Weigh bags at home and check your allowance first; our <a href="flight-baggage-tips.html">flight baggage tips</a> cover how to avoid surprise charges.</p>
<h2>Give yourself extra time at the airport</h2>
<p>Check-in, security and boarding all take longer with children and strollers. Arrive earlier than you would on your own, and use online check-in where the airline allows it. Many airlines let families with young children board early, so listen out for the announcement. Ask at check-in whether you can take the stroller to the aircraft door.</p>
<h2>Help small ears during take-off and landing</h2>
<p>Pressure changes can be uncomfortable for children. Feeding a baby, or giving an older child a drink or something to chew during take-off and descent, often helps. If your child has a cold or an ear problem, speak to a doctor before flying.</p>
<h2>Plan the arrival</h2>
<p>Arrival halls in Lahore, Karachi and Islamabad can be busy, especially on peak dates. Arrange for someone to meet you, keep a phone charged with local numbers saved, and have a light layer ready for children if the weather at home is different from the UAE. If you live in the northern emirates, compare fares from Sharjah too, such as <a href="../flights/shj-to-khi.html">Sharjah to Karachi</a>, which can save a long drive with sleepy children.</p>
""",
        "faq": [
            ("Is a direct flight better than a cheaper connecting flight with children?", "Usually, yes. A direct flight avoids a second boarding, a connection risk and extra waiting time, which matters more with young children than a small price difference."),
            ("Can I get a bassinet seat for my baby?", "Many airlines offer bassinet positions on longer aircraft, but they are limited and depend on the baby's size and the aircraft. Request one as early as possible through the airline."),
            ("How early should families arrive at the airport?", "Allow more time than you would travelling alone. Check the airline's recommended check-in time and add extra time for strollers, queues and children's needs."),
        ],
    },
]

# ---------------------------------------------------------------- helpers
e = html.escape

def route_slug(f, t):
    return f"{f.lower()}-to-{t.lower()}"

def head(title, desc, path, extra_schema=None, depth=0):
    up = "../" * depth
    canon = f"{BASE}/{path}" if path != "index.html" else f"{BASE}/"
    schemas = [{
        "@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": f"{BASE}/", "sameAs": ["https://www.facebook.com/profile.php?id=61596959441630"],
    }]
    if extra_schema:
        schemas += extra_schema
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<!-- Google tag (Analytics) -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-K43LH6NP"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
</script>
<!-- Travelpayouts Drive -->
<script nowprocket data-noptimize="1" data-cfasync="false" data-wpfc-render="false" seraph-accel-crit="1" data-no-defer="1" data-cmp-ab="2">
  (function () {{
      var script = document.createElement("script");
      script.async = 1;
      script.setAttribute("data-cmp-ab","2");
      script.src = 'https://emrldco.com/NjExNDMy.js?t=611432';
      document.head.appendChild(script);
  }})();
</script>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index, follow">
<!-- Google Search Console: paste your verification meta tag on the next line -->
<!-- GSC_VERIFICATION -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}/assets/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{BASE}/assets/og-image.jpg">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%E2%9C%88%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="{up}assets/style.css">
{ld}
</head>
<body>
<header><div class="wrap nav">
  <a class="logo" href="{up}index.html">Sky<span>Flight</span> Deals</a>
  <nav><a href="{up}flights/index.html">Routes</a><a href="{up}guides/index.html">Travel guides</a><a href="{up}about.html">About</a></nav>
</div></header>
"""

def foot(depth=0):
    up = "../" * depth
    return f"""
<footer><div class="wrap">
  <div class="fcols">
    <div><strong>{SITE}</strong><p>Free flight price comparison. We are not an airline or travel agent and do not take payments.</p></div>
    <div><strong>Popular</strong>
      <a href="{up}flights/dxb-to-lhe.html">Dubai to Lahore</a>
      <a href="{up}flights/dxb-to-khi.html">Dubai to Karachi</a>
      <a href="{up}flights/dxb-to-isb.html">Dubai to Islamabad</a>
      <a href="{up}flights/lhe-to-jed.html">Lahore to Jeddah</a></div>
    <div><strong>Site</strong>
      <a href="{up}about.html">About</a>
      <a href="{up}affiliate-disclosure.html">Affiliate disclosure</a>
      <a href="{up}privacy.html">Privacy policy</a>
      <a href="https://www.facebook.com/profile.php?id=61596959441630" target="_blank" rel="noopener">Follow us on Facebook</a></div>
  </div>
  <p class="small">Prices and availability are set by airlines and travel agencies and can change at any time. We may earn a commission when you book through our links, at no extra cost to you.</p>
  <p class="small">© {YEAR} {SITE}</p>
</div></footer>
<script src="{up}assets/config.js"></script>
<script src="{up}assets/app.js"></script>
</body></html>
"""

def search_form(f="", t=""):
    return f"""
<form class="search" data-search autocomplete="off">
  <div class="trip">
    <label><input type="radio" name="trip" value="return" checked> Return</label>
    <label><input type="radio" name="trip" value="oneway"> One way</label>
  </div>
  <div class="grid">
    <div class="field"><label>From</label><input name="from" list="airports" placeholder="e.g. DXB" value="{f}" required></div>
    <div class="field"><label>To</label><input name="to" list="airports" placeholder="e.g. LHE" value="{t}" required></div>
    <div class="field"><label>Depart</label><input name="depart" type="date" required></div>
    <div class="field" data-ret><label>Return</label><input name="ret" type="date"></div>
    <div class="field"><label>Adults</label><select name="pax">{''.join(f'<option>{i}</option>' for i in range(1,10))}</select></div>
    <button class="btn" type="submit">Search flights</button>
  </div>
  <div class="err" data-err></div>
  <a class="btn golink" data-go target="_blank" rel="noopener sponsored"></a>
  <p class="hint">Type a 3-letter airport code. You'll see live prices from our booking partner.</p>
</form>
<datalist id="airports">{''.join(f'<option value="{k}">{v[0]}</option>' for k,v in AIRPORTS.items())}</datalist>
"""

def faq_html(faqs):
    items = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    return f'<section class="faq"><h2>Frequently asked questions</h2>{items}</section>'

def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i+1, "name": n, "item": f"{BASE}/{u}"} for i, (n, u) in enumerate(items)]}

def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(content)

# ---------------------------------------------------------------- build
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
src_assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
shutil.copytree(src_assets, os.path.join(OUT, "assets"))

urls = []

# Route pages
def route_card(f, t, up=""):
    return f'<a class="route" href="{up}flights/{route_slug(f,t)}.html"><div class="r">{AIRPORTS[f][0]} → {AIRPORTS[t][0]}</div><div class="c">{f} – {t}</div><div class="go">Compare fares →</div></a>'

for f, t, dur, airlines, note in ROUTES:
    fc, fa, fcty = AIRPORTS[f]
    tc, ta, tcty = AIRPORTS[t]
    slug = route_slug(f, t)
    path = f"flights/{slug}.html"
    title = f"Cheap Flights from {fc} to {tc} ({f}–{t}) | {SITE}"
    desc = f"Compare cheap flights from {fc} to {tc}. Flight time {dur}. Find the lowest fares from {airlines.split(',')[0]} and more, with no booking fees."
    faqs = [
        (f"How long is the flight from {fc} to {tc}?", f"A non-stop flight from {fc} ({f}) to {tc} ({t}) takes {dur}. Flights with a stop take longer."),
        (f"Which airlines fly from {fc} to {tc}?", f"Airlines that have served this route include {airlines}. Schedules change, so the search results show what is flying on your dates."),
        (f"When is the cheapest time to fly from {fc} to {tc}?", "Mid-week departures and dates away from Eid, school holidays and year-end are usually cheapest. Use the price calendar to compare a whole month."),
        (f"Which airport do flights to {tc} arrive at?", f"Flights land at {ta} ({t})."),
    ]
    related = [r for r in ROUTES if (r[0] == f or r[1] == t) and (r[0], r[1]) != (f, t)][:6]
    body = f"""
<div class="hero small"><div class="wrap">
  <p class="crumbs"><a href="../index.html">Home</a> › <a href="index.html">Routes</a> › {fc} to {tc}</p>
  <h1>Cheap flights from {fc} to {tc}</h1>
  <p>{e(note)} Compare fares from many airlines and agencies in one search.</p>
</div></div>
<div class="wrap">{search_form(f, t)}</div>
<main class="wrap content">
  <section>
    <h2>{fc} to {tc} flight facts</h2>
    <table class="facts">
      <tr><th>Departure airport</th><td>{fa} ({f}), {fcty}</td></tr>
      <tr><th>Arrival airport</th><td>{ta} ({t}), {tcty}</td></tr>
      <tr><th>Non-stop flight time</th><td>{dur}</td></tr>
      <tr><th>Airlines on this route</th><td>{airlines}</td></tr>
    </table>
    <p class="small">Flight times are approximate. Airlines and schedules change; your search results show current options.</p>
  </section>
  <section>
    <h2>Tips for cheaper {fc}–{tc} flights</h2>
    <ul>
      <li>Compare mid-week departures (Tuesday and Wednesday are often cheaper).</li>
      <li>Book early for Eid, school holidays and December, when seats sell out.</li>
      <li>Check the full price including checked baggage before you choose a fare.</li>
      <li>Look at nearby airports too: they can be much cheaper on some dates.</li>
    </ul>
  </section>
  <section class="widget-slot" data-widget>Live price calendar loads here once your affiliate widget is added.</section>
  {faq_html(faqs)}
  <section><h2>Related routes</h2><div class="routes">{''.join(route_card(a,b,'../') for a,b,*_ in related)}</div></section>
</main>
"""
    schema = [faq_schema(faqs), crumbs_schema([("Home", ""), ("Routes", "flights/index.html"), (f"{fc} to {tc}", path)])]
    write(path, head(title, desc, path, schema, 1) + body + foot(1))
    urls.append(path)

# Routes index
cards = "".join(route_card(f, t, "../") for f, t, *_ in ROUTES)
write("flights/index.html", head(f"Popular Flight Routes | {SITE}", "Browse popular flight routes from the UAE, Pakistan and beyond, and compare cheap fares.", "flights/index.html", None, 1) +
      f'<div class="hero small"><div class="wrap"><h1>Popular flight routes</h1><p>Pick a route to compare fares and see flight facts.</p></div></div><main class="wrap content"><div class="routes">{cards}</div></main>' + foot(1))
urls.append("flights/index.html")

# Guides
for g in GUIDES:
    path = f"guides/{g['slug']}.html"
    art = {"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["desc"],
           "datePublished": TODAY, "dateModified": TODAY, "author": {"@type": "Organization", "name": SITE},
           "publisher": {"@type": "Organization", "name": SITE}, "mainEntityOfPage": f"{BASE}/{path}"}
    schema = [art, crumbs_schema([("Home", ""), ("Guides", "guides/index.html"), (g["title"], path)])]
    if g.get("faq"):
        schema.append(faq_schema(g["faq"]))
    body = f"""
<div class="hero small"><div class="wrap">
  <p class="crumbs"><a href="../index.html">Home</a> › <a href="index.html">Guides</a></p>
  <h1>{e(g['title'])}</h1><p>{e(g['desc'])}</p>
</div></div>
<main class="wrap content article">
  <p class="small">Updated {TODAY}</p>
  {g['body']}
  <div class="cta"><strong>Find your fare</strong><p>Compare prices from many airlines in one search.</p><a class="btn" href="../index.html">Search flights</a></div>
  {faq_html(g['faq']) if g.get('faq') else ''}
</main>
"""
    write(path, head(f"{g['title']} | {SITE}", g["desc"], path, schema, 1) + body + foot(1))
    urls.append(path)

glist = "".join(f'<a class="card" href="{g["slug"]}.html"><h3>{e(g["title"])}</h3><p>{e(g["desc"])}</p></a>' for g in GUIDES)
write("guides/index.html", head(f"Travel Guides & Cheap Flight Tips | {SITE}", "Guides to finding cheaper flights from the UAE and Pakistan: best times to fly, Umrah flights, baggage and airports.", "guides/index.html", None, 1) +
      f'<div class="hero small"><div class="wrap"><h1>Travel guides</h1><p>Practical tips to help you pay less for flights.</p></div></div><main class="wrap content"><div class="why">{glist}</div></main>' + foot(1))
urls.append("guides/index.html")

# Home
top = ROUTES[:8]
home = head(f"{SITE} | Compare Cheap Flights from UAE, Pakistan & Worldwide",
            "Compare cheap flights from hundreds of airlines. Find the best fares from Dubai, Sharjah, Abu Dhabi, Pakistan and worldwide, with no booking fees.",
            "index.html") + f"""
<div class="hero"><div class="wrap">
  <h1>Compare cheap flights from hundreds of airlines in seconds</h1>
  <p>Search once and see fares from airlines and travel agencies side by side. Free to use, with no booking fees from us.</p>
</div></div>
<div class="wrap">{search_form()}</div>
<main class="wrap content">
  <section><h2>Popular routes</h2><p class="sub">Compare fares on the routes our visitors search most.</p>
    <div class="routes">{''.join(route_card(f,t) for f,t,*_ in top)}</div>
    <p><a href="flights/index.html">See all routes →</a></p></section>
  <section class="widget-slot" data-widget>Live price calendar loads here once your affiliate widget is added.</section>
  <section><h2>Why search with {SITE}?</h2>
    <div class="why">
      <div class="card"><h3>Compare everything</h3><p>Fares from airlines and online travel agencies in one search.</p></div>
      <div class="card"><h3>No extra fees</h3><p>Searching is free. You pay the seller's price, nothing added by us.</p></div>
      <div class="card"><h3>Gulf and South Asia focus</h3><p>Detailed pages for UAE, Pakistan and Saudi routes, plus worldwide search.</p></div>
      <div class="card"><h3>Honest tips</h3><p>Guides on when to book, which airport to use and how to avoid baggage fees.</p></div>
    </div></section>
  <section><h2>Latest travel guides</h2>
    <div class="why">{''.join(f'<a class="card" href="guides/{g["slug"]}.html"><h3>{e(g["title"])}</h3><p>{e(g["desc"])}</p></a>' for g in GUIDES[:3])}</div></section>
</main>
""" + foot()
write("index.html", home)
urls.insert(0, "index.html")

# Static pages
static = {
    "about.html": ("About Us", "About Sky Flight Deals, a free flight comparison site.",
        f"<p>{SITE} is a free flight comparison website. We help travellers, especially those flying between the UAE, Pakistan, Saudi Arabia and the UK, find cheaper fares.</p><p>We are not an airline or travel agent, and we never take payments. When you search, we send you to a trusted booking partner to see live prices and book directly with them.</p>"),
    "affiliate-disclosure.html": ("Affiliate Disclosure", "How Sky Flight Deals earns money.",
        f"<p>{SITE} is reader-supported. Some links on this site are affiliate links. If you book a flight after clicking one, we may earn a small commission from the booking partner.</p><p>This costs you nothing extra: you pay the same price as booking directly. Commissions help us keep the site free.</p>"),
    "privacy.html": ("Privacy Policy", "Sky Flight Deals privacy policy.",
        f"<p>Last updated: {TODAY}</p><h2>What we collect</h2><p>This site does not ask you to create an account and does not collect your name, email or payment details. Your search choices are sent to our booking partner when you click search.</p><h2>Cookies</h2><p>Our booking partners and any embedded widgets may set cookies to track referrals and show prices. Their own privacy policies apply on their sites.</p><h2>Analytics</h2><p>We use Google Analytics to understand how many people visit the site and which pages are useful. Google Analytics uses cookies and collects information such as pages viewed, device type and approximate location. We do not use it to identify you personally. You can learn more in Google's privacy policy or opt out with the Google Analytics opt-out browser add-on.</p><h2>Changes</h2><p>We may update this policy and will change the date above when we do.</p>"),
}
for path, (t, d, b) in static.items():
    write(path, head(f"{t} | {SITE}", d, path) + f'<div class="hero small"><div class="wrap"><h1>{t}</h1></div></div><main class="wrap content article">{b}</main>' + foot())
    urls.append(path)

write("404.html", head(f"Page not found | {SITE}", "Page not found.", "404.html") +
      '<div class="hero small"><div class="wrap"><h1>Page not found</h1><p>Try a <a style="color:#ffb703" href="index.html">new flight search</a>.</p></div></div>' + foot())

# Sitemap + robots
sm = "\n".join(f"  <url><loc>{BASE}/{'' if u=='index.html' else u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}\n</urlset>\n')
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
write(".nojekyll", "")
# Google Search Console ownership file (do not remove)
write("google49398e4390b109ee.html", "google-site-verification: google49398e4390b109ee.html")

print(f"Built {len(urls)} pages into {OUT} for {BASE}")
