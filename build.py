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
    "DMM": ("Dammam", "King Fahd International Airport", "Saudi Arabia"),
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
    ("SHJ", "ISB", "about 3 hours 10 minutes", "Air Arabia and PIA", "A popular budget option for Islamabad and Rawalpindi travellers from the Northern Emirates."),
    ("SHJ", "MUX", "about 2 hours 40 minutes", "Air Arabia", "A direct budget link to southern Punjab from Sharjah."),
    ("SHJ", "SKT", "about 3 hours", "Air Arabia", "Handy for families in Sialkot, Gujranwala and Gujrat, flying from Sharjah."),
    ("AUH", "KHI", "about 2 hours 15 minutes", "Etihad, Air Arabia Abu Dhabi and PIA", "A short hop for Abu Dhabi and Al Ain residents heading to Karachi."),
    ("KHI", "DXB", "about 2 hours 15 minutes", GULF_PK, "The return leg for Karachi travellers heading back to Dubai."),
    ("ISB", "DXB", "about 3 hours 15 minutes", GULF_PK, "The return leg for Islamabad and Rawalpindi travellers heading back to Dubai."),
    ("DXB", "JED", "about 2 hours 50 minutes", "Emirates, flydubai and Saudia", "Popular with Umrah travellers and families based in the UAE."),
    ("DXB", "RUH", "about 1 hour 50 minutes", "Emirates, flydubai, Saudia and flynas", "A short business and family route between the two Gulf capitals."),
    ("DOH", "KHI", "about 2 hours 30 minutes", "Qatar Airways and PIA", "Busy with Pakistani workers and families living in Qatar."),
    ("DOH", "ISB", "about 3 hours", "Qatar Airways and PIA", "Connects Qatar with Islamabad, Rawalpindi and northern Pakistan."),
    ("RUH", "LHE", "about 4 hours 15 minutes", "Saudia and PIA", "A key route for Pakistanis working in Riyadh and the central region."),
    ("DMM", "KHI", "about 2 hours 45 minutes", "flynas, Fly Jinnah and PIA", "A direct link for Pakistanis living and working in Dammam, Khobar and the Eastern Province."),
    ("JED", "LHE", "about 5 hours", "Saudia, PIA, Airblue, AirSial and Fly Jinnah", "The return leg for Umrah travellers and workers heading home to Punjab from Jeddah."),
    ("RUH", "KHI", "about 3 hours 15 minutes", "Saudia, flynas and PIA", "A busy link for Pakistanis working in Riyadh and families travelling to Karachi and Sindh."),
    ("DOH", "PEW", "about 3 hours", "Qatar Airways", "A direct route from Qatar to Peshawar, popular with workers and families from Khyber Pakhtunkhwa."),
    ("JED", "KHI", "about 4 hours", "Saudia, flynas, flyadeal, PIA, Airblue, AirSial and Fly Jinnah", "The return leg for Umrah pilgrims and workers heading home to Karachi and Sindh from Jeddah."),
    ("JED", "ISB", "about 5 hours", "Saudia, PIA, Airblue, AirSial and Fly Jinnah", "A busy route home for Umrah travellers and workers from Islamabad, Rawalpindi and northern Pakistan."),
    ("LHE", "DOH", "about 3 hours 45 minutes", "Qatar Airways and PIA", "The return leg for Pakistani workers and families heading back to Qatar from Lahore."),
    ("KHI", "SHJ", "about 2 hours 15 minutes", "Air Arabia and PIA", "A budget-friendly return route from Karachi to Sharjah and the Northern Emirates."),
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
    {
        "slug": "cheap-flights-to-pakistan-for-eid",
        "title": "Cheap Flights to Pakistan for Eid: When to Book and How to Save",
        "desc": "How to find cheaper Eid flights from the UAE, Saudi Arabia and Qatar to Lahore, Karachi, Islamabad and Peshawar, and when to book.",
        "body": """
<p>Eid is the busiest time of year on flights to Pakistan. Thousands of families travel in the same few days, so seats sell fast and fares rise. You can still keep the cost down with some planning.</p>
<h2>Book earlier than you think</h2>
<p>For Eid travel, the best fares usually go two to three months ahead. Waiting until the last two weeks almost always means paying more, especially on Thursday and Friday departures. As soon as your leave is confirmed, start comparing.</p>
<h2>Shift your dates by a few days</h2>
<p>Flying three to five days before the rush, or returning a few days after Eid, can make a big difference. The day before Eid and the first day back to work are usually the most expensive.</p>
<h2>Compare all nearby airports</h2>
<ul>
<li>In the UAE, compare Dubai, Sharjah and Abu Dhabi.</li>
<li>In Pakistan, check the city closest to your family as well as the bigger airports. Sialkot, Multan and Peshawar are sometimes cheaper than Lahore or Islamabad.</li>
<li>Consider flying into one city and out of another if it suits your plans.</li>
</ul>
<h2>Watch the baggage</h2>
<p>Eid trips often mean gifts and heavy bags. A low fare without checked baggage can end up costing more once you add luggage, so always compare the total price.</p>
<h2>Popular Eid routes</h2>
<p>Start your search with <a href="../flights/dxb-to-lhe.html">Dubai to Lahore</a>, <a href="../flights/dxb-to-khi.html">Dubai to Karachi</a>, <a href="../flights/shj-to-pew.html">Sharjah to Peshawar</a> or <a href="../flights/doh-to-isb.html">Doha to Islamabad</a>.</p>
""",
        "faq": [
            ("When should I book flights to Pakistan for Eid?", "For the best choice and prices, book two to three months before Eid. Prices usually rise sharply in the final few weeks."),
            ("Which days are cheapest to fly around Eid?", "Departures a few days before the main rush and returns a few days after Eid are usually cheaper than the days immediately around it."),
        ],
    },
    {
        "slug": "direct-vs-connecting-flights-uae-to-pakistan",
        "title": "Direct vs Connecting Flights from the UAE to Pakistan",
        "desc": "Should you pay more for a direct flight or save with a connection? A simple guide for UAE to Pakistan travellers.",
        "body": """
<p>Most routes between the UAE and Pakistan have direct flights, but connecting options sometimes appear at lower prices. Here is how to decide which is better for your trip.</p>
<h2>Why direct flights are usually best</h2>
<ul>
<li>The journey is short, usually two to three hours, so a connection can double or triple your travel time.</li>
<li>There is less risk of missed connections or delayed bags.</li>
<li>They are easier for families with children and elderly parents.</li>
</ul>
<h2>When a connection can make sense</h2>
<ul>
<li>When the saving is large and you are travelling alone with light luggage.</li>
<li>When no direct flight goes to the city you need on your dates.</li>
<li>When you want to combine the trip with a stop in another city.</li>
</ul>
<h2>Things to check before booking a connection</h2>
<ul>
<li>Is it one ticket? A single ticket protects you if the first flight is delayed.</li>
<li>How long is the layover? Very short connections are risky; very long ones are tiring.</li>
<li>Will your bags be checked through to your final destination?</li>
<li>Do you need a visa or transit permission for the connecting country?</li>
</ul>
<h2>Compare both in one search</h2>
<p>Our search shows direct and connecting options side by side. Try <a href="../flights/dxb-to-isb.html">Dubai to Islamabad</a> or <a href="../flights/auh-to-khi.html">Abu Dhabi to Karachi</a> and compare total travel time as well as price.</p>
""",
        "faq": [
            ("Are there direct flights from Dubai to Pakistan?", "Yes. Several airlines fly non-stop from Dubai to major Pakistani cities including Lahore, Karachi, Islamabad, Peshawar, Multan and Sialkot."),
            ("Is a connecting flight cheaper than a direct flight to Pakistan?", "Sometimes, but not always. Compare the total price and travel time, and check that the trip is booked on one ticket."),
        ],
    },
    {
        "slug": "saudi-arabia-to-pakistan-flights-guide",
        "title": "Saudi Arabia to Pakistan Flights: Tips for Workers and Families",
        "desc": "Practical tips for cheaper flights from Riyadh, Jeddah and Dammam to Lahore, Karachi and Islamabad.",
        "body": """
<p>Saudi Arabia is home to a large Pakistani community, and flights home are one of the biggest yearly costs for many families. These tips help you find better fares.</p>
<h2>Choose the right Saudi airport</h2>
<p>Riyadh, Jeddah and Dammam all have flights to Pakistan. If you live between two cities, compare both, as prices can differ a lot on the same dates.</p>
<h2>Avoid the busiest periods</h2>
<ul>
<li>Fares rise around Eid, school holidays and the end of Ramadan.</li>
<li>After Hajj season, flights from Jeddah can be very busy.</li>
<li>Mid-week departures are often cheaper than weekends.</li>
</ul>
<h2>Low-cost or full-service?</h2>
<p>Low-cost airlines can be much cheaper, but checked bags and meals usually cost extra. If you are carrying gifts or heavy luggage home, add the bag price before you compare.</p>
<h2>Keep your documents ready</h2>
<p>Make sure your passport, residence permit and any exit and re-entry permission are valid for your travel dates before you book. Check the latest rules with the official authorities, as they can change.</p>
<h2>Popular routes</h2>
<p>See <a href="../flights/ruh-to-lhe.html">Riyadh to Lahore</a> and <a href="../flights/ruh-to-isb.html">Riyadh to Islamabad</a>, or Umrah routes like <a href="../flights/lhe-to-jed.html">Lahore to Jeddah</a>.</p>
""",
        "faq": [
            ("Which airlines fly from Saudi Arabia to Pakistan?", "Airlines that have served these routes include Saudia, PIA, flynas and Airblue. Schedules change, so search your dates to see current options."),
            ("What is the cheapest month to fly from Saudi Arabia to Pakistan?", "Months away from Eid, Hajj and school holidays are usually cheapest. Use the price calendar to compare a whole month."),
        ],
    },
    {
        "slug": "first-time-flying-gulf-to-pakistan",
        "title": "First Time Flying from the Gulf to Pakistan: A Step-by-Step Airport Guide",
        "desc": "A calm, practical walkthrough for first-time flyers travelling from the UAE, Saudi Arabia or Qatar to Pakistan, from booking to arrival.",
        "body": """
<p>Your first flight home can feel stressful, especially if you are travelling alone, have just started a job in the Gulf, or are flying with family for the first time. The good news is that every airport follows the same basic steps. This guide walks you through them in order, so you know what to expect on the day.</p>
<h2>Before you book</h2>
<p>Check that the name on your ticket matches your passport exactly, including the spelling of every part of your name. A small mismatch can cause problems at check-in. Make sure your passport and your residence permit are valid for your whole trip, and confirm with your employer or sponsor if you need any permission to travel. Rules can change, so check the latest information with the official authorities rather than relying on what friends tell you.</p>
<p>When you compare fares, look at the total price, not just the headline number. A cheap ticket without checked baggage can cost more once you add a bag, which matters if you are carrying gifts. Routes like <a href="../flights/dxb-to-lhe.html">Dubai to Lahore</a>, <a href="../flights/ruh-to-isb.html">Riyadh to Islamabad</a> and <a href="../flights/doh-to-khi.html">Doha to Karachi</a> have both low-cost and full-service options, so compare both.</p>
<h2>The week before you fly</h2>
<ul>
<li><strong>Read your booking confirmation.</strong> Note the departure terminal, your baggage allowance and whether meals are included.</li>
<li><strong>Weigh your bags at home.</strong> A cheap luggage scale saves arguments and repacking at the counter.</li>
<li><strong>Check in online if the airline allows it.</strong> Many airlines open online check-in a day or two before departure, which can save time at the airport.</li>
<li><strong>Save important numbers.</strong> Keep the airline contact number and the phone number of the person meeting you in Pakistan in your phone and on paper.</li>
</ul>
<h2>What to keep in your hand luggage</h2>
<p>Keep everything you cannot lose in the bag that stays with you: passport, residence card, printed or saved ticket, phone, charger, any medicines you need, and a small amount of cash. Liquids, sharp objects and power banks have special rules, so check your airline's guidance before you pack. Power banks usually have to travel in hand luggage, not in checked bags.</p>
<h2>On the day: step by step</h2>
<ul>
<li><strong>Arrive early.</strong> International flights from busy Gulf airports can have long queues, especially before Eid and holidays. Plan to arrive well before the time your airline recommends.</li>
<li><strong>Check in and drop your bags.</strong> Show your passport and residence card. Keep your baggage tag receipt safe until you collect your bags.</li>
<li><strong>Pass immigration.</strong> Have your passport ready and follow the signs for departures. Some airports have e-gates for residents; if you are unsure, join the staffed counter.</li>
<li><strong>Go through security.</strong> Remove laptops, liquids and metal items when asked. Keep your boarding pass in your hand.</li>
<li><strong>Find your gate.</strong> Check the departure screens, as gates can change. Boarding often closes well before departure, so do not wander too far.</li>
</ul>
<h2>On board</h2>
<p>Most flights from the Gulf to Pakistan are short, so the time passes quickly. Fill in any arrival forms the crew hands out before landing, and keep your pen and passport within reach. If you feel nervous, tell the cabin crew; they help first-time flyers every day.</p>
<h2>Arriving in Pakistan</h2>
<p>After landing, follow the signs for arrivals and immigration, then baggage claim. Use your baggage tag to check you have the right bag, as many bags look alike. Customs rules apply to items such as electronics and large amounts of cash, so read the official guidance before you travel if you are bringing gifts. Arrival halls can be crowded, so agree a clear meeting point with your family in advance.</p>
<h2>Flying back to the Gulf</h2>
<p>Book your return with the same care. Return flights fill up after Eid and at the end of school holidays, so if your dates are fixed, book early. Check that your residence permit will still be valid on the day you return.</p>
<p>Once you have done the journey once, it gets much easier. Start by comparing routes from your city, such as <a href="../flights/dxb-to-lhe.html">Dubai to Lahore</a>, and see which day of the week gives you the best total price.</p>
""",
        "faq": [
            ("How early should I reach the airport for an international flight from the Gulf?", "Follow the time your airline recommends and add extra time on busy dates such as Eid and school holidays, when queues at check-in and immigration can be long."),
            ("What documents do I need to fly from the UAE or Saudi Arabia to Pakistan?", "You will normally need your passport, your ticket and your residence card. Requirements can change, so check the latest rules with your airline and the official authorities before you travel."),
            ("Can I carry a power bank on the plane?", "Power banks are usually allowed only in hand luggage, not in checked bags, and airlines may limit their size. Check your airline's rules before packing."),
        ],
    },
    {
        "slug": "one-way-vs-return-tickets-gulf-pakistan",
        "title": "One-Way or Return Ticket? How to Choose for Gulf–Pakistan Trips",
        "desc": "When a one-way ticket makes sense, when a return saves money, and how workers, students and families flying between the Gulf and Pakistan can choose well.",
        "body": """
<p>If you live in the UAE, Saudi Arabia or Qatar and fly home to Pakistan, one question comes up every time: should you book a return ticket now, or two one-way tickets? There is no single right answer. It depends on how sure you are of your dates, how long you will stay, and what your airline and employer expect. This guide explains the trade-offs in plain language so you can decide with confidence.</p>
<h2>How one-way and return fares are priced</h2>
<p>On many routes between the Gulf and Pakistan, a return ticket is simply the price of two one-way flights added together. This is common with low-cost airlines, which price each flight separately. With full-service airlines, a return can sometimes cost less than two one-ways, but not always. The only way to know for your dates is to compare both options side by side. On a busy route such as <a href="../flights/dxb-to-lhe.html">Dubai to Lahore</a>, try searching a return trip and then two separate one-way trips, and compare the total price including baggage.</p>
<h2>When a return ticket is usually the better choice</h2>
<ul>
<li><strong>Your dates are fixed.</strong> If you know exactly when your leave starts and ends, a return ticket locks in both flights at once.</li>
<li><strong>You are travelling at a peak time.</strong> Return flights to the Gulf fill up quickly after Eid and at the end of school holidays. Booking the return leg early protects you from last-minute price jumps.</li>
<li><strong>Your employer or sponsor asks for proof.</strong> Some employers want to see a confirmed return date before approving leave. Check what your company requires.</li>
<li><strong>Entry rules may ask for onward travel.</strong> Some countries and airlines may ask visitors to show a return or onward ticket. Rules vary by passport and visa type, so check with your airline and the official authorities before you travel.</li>
</ul>
<h2>When two one-way tickets can work better</h2>
<ul>
<li><strong>Your return date is uncertain.</strong> If you may need to stay longer to care for a family member, attend a wedding or finish paperwork, a one-way ticket avoids change fees on a return leg you might not use.</li>
<li><strong>You want to mix airlines.</strong> You might fly out on a low-cost airline from Sharjah and come back on a full-service airline with a bigger baggage allowance, because you will be carrying more on the way back.</li>
<li><strong>You are flying into one city and out of another.</strong> For example, you could land in Islamabad to visit family in the north, then fly back from Lahore. One-way tickets make this kind of open-jaw trip simple.</li>
<li><strong>You are relocating.</strong> Workers finishing a contract and students starting a course abroad often need only one direction.</li>
</ul>
<h2>Tips for Umrah and Saudi Arabia trips</h2>
<p>Umrah travellers from Pakistan often book a package that includes return flights. If you are booking flights yourself, compare the return fare with one-way options, and remember that flights out of Jeddah can be busy at the end of popular travel periods. Routes such as <a href="../flights/jed-to-lhe.html">Jeddah to Lahore</a> have several airlines, so it is worth checking each one. Always confirm what your visa and package conditions say about travel dates before booking.</p>
<h2>Watch the hidden costs</h2>
<p>A cheaper headline fare can end up costing more. Before you choose, check these points for each ticket:</p>
<ul>
<li><strong>Baggage allowance.</strong> Low-cost one-way fares often include little or no checked baggage. Adding bags later can be expensive, especially on the trip home from Pakistan when bags are heavy with gifts and food.</li>
<li><strong>Change and cancellation rules.</strong> A flexible fare costs more upfront but can save money if your plans move. Read the fare rules before you pay.</li>
<li><strong>No-show rules.</strong> With some airlines, if you miss the first flight of a return ticket, the return leg may be cancelled automatically. If there is any chance you will not take the outbound flight, ask the airline how they handle it.</li>
<li><strong>Payment and currency.</strong> Prices can look different depending on the currency and card you use. Compare the final amount on the payment page.</li>
</ul>
<h2>A simple way to decide</h2>
<p>Ask yourself three questions. First, how sure am I of both dates? Second, will I need a different baggage allowance on each leg? Third, does my employer, sponsor or visa need a confirmed return? If you are sure of your dates and need proof of return, book a return. If your plans may change or you want different airlines each way, compare one-way tickets. If you are in Qatar, routes like <a href="../flights/doh-to-isb.html">Doha to Islamabad</a> are a good place to test both options.</p>
<p>Whatever you choose, search a few different days. Moving your trip by a day or two often changes the price more than the choice between one-way and return.</p>
""",
        "faq": [
            ("Is a return ticket always cheaper than two one-way tickets?", "Not always. Low-cost airlines usually price each flight separately, so a return is often just two one-way fares added together. Full-service airlines sometimes offer better return fares. Compare both for your dates."),
            ("Can I fly to Pakistan on a one-way ticket from the UAE or Saudi Arabia?", "Residents returning home usually can, but rules depend on your passport, residence status and airline. Check with your airline and the official authorities before you book."),
            ("What happens if I miss the first flight on a return ticket?", "With some airlines, missing the outbound flight can cancel the return leg. Read the fare rules or ask the airline before you travel if there is any chance your plans will change."),
        ],
    },
    {
        "slug": "ramadan-travel-tips-gulf-pakistan",
        "title": "Flying During Ramadan: Practical Tips for Gulf–Pakistan Travellers",
        "desc": "How to plan flights during Ramadan between the UAE, Saudi Arabia, Qatar and Pakistan: choosing flight times, fasting on the move, Umrah crowds and booking before Eid.",
        "body": """
<p>Many families in the UAE, Saudi Arabia and Qatar want to spend at least part of Ramadan with relatives in Pakistan, and many people in Pakistan plan Umrah during the holy month. Travelling while fasting is very doable, but it takes a little more planning than a normal trip. This guide covers how to pick your flight times, how to look after yourself on the journey, and how to avoid the rush that builds up towards Eid.</p>
<h2>Why Ramadan changes the way you book</h2>
<p>Demand on Gulf–Pakistan routes usually rises during Ramadan, and it climbs sharply in the last ten days as people head home for Eid. Umrah demand into Jeddah and Madinah is also high during the month, especially in its final days. Because of this, seats on popular days can sell out and fares often go up the closer you get to Eid. If you already know you will travel, it usually pays to search early and compare a few different dates. On a busy route such as <a href="../flights/dxb-to-lhe.html">Dubai to Lahore</a>, moving your trip by even one or two days can make a real difference.</p>
<h2>Choosing the right flight time</h2>
<p>When you are fasting, the time of your flight matters as much as the price. Think about where you will be at suhoor and iftar.</p>
<ul>
<li><strong>Early morning flights</strong> let you have suhoor at home before heading to the airport, and you land with the day still ahead of you. They suit people who feel tired later in the day.</li>
<li><strong>Flights that land after iftar</strong> mean you break your fast on board or at the airport. Some airlines offer dates and water for iftar on board, but this varies, so pack your own just in case.</li>
<li><strong>Late night flights</strong> after taraweeh can be quieter and are often popular with families, but arriving very late can be hard on children and older relatives.</li>
<li><strong>Avoid tight connections.</strong> If you are not flying non-stop, give yourself enough time between flights so you are not rushing through an airport while fasting.</li>
</ul>
<h2>Fasting on the journey</h2>
<p>Many travellers choose to keep their fast while flying, and many take the travel concession and make up the day later. That decision is personal, so ask a scholar you trust if you are unsure. Whatever you decide, a few simple habits help:</p>
<ul>
<li>Eat a balanced suhoor with slow-release foods and plenty of water, and go easy on very salty or fried food before a flight.</li>
<li>Carry an empty water bottle through security and fill it after, so you are ready for iftar.</li>
<li>Pack a few dates and a light snack in your hand luggage in case iftar falls while you are in the air or waiting at the gate.</li>
<li>Remember that iftar time depends on where you are, not where you started. Prayer time apps that use your location can help.</li>
<li>If you take regular medicine or have a health condition, speak to your doctor before deciding to fast while travelling.</li>
</ul>
<h2>Umrah travel during Ramadan</h2>
<p>Umrah in Ramadan is very popular, so plan well ahead. If you are flying from Pakistan, routes such as <a href="../flights/lhe-to-jed.html">Lahore to Jeddah</a> are busy throughout the month. Make sure your visa, hotel and transport are confirmed before you pay for flights, and check the latest official requirements with your airline, travel agent and the Saudi authorities, as rules and procedures can change. Expect crowds at the airport and at the Haram, and keep some flexibility in your plans.</p>
<h2>Booking around Eid</h2>
<p>The exact date of Eid depends on the moon sighting, so it may not be confirmed until the last moment. This makes booking tricky. A few ways to handle it:</p>
<ul>
<li>Look at flexible fares that allow date changes, and read the change rules before you pay.</li>
<li>Book your return to the Gulf early. Flights back after Eid often fill quickly because everyone returns to work and school at the same time.</li>
<li>Compare nearby airports. Sharjah, Dubai and Abu Dhabi all have flights to Pakistan, and in Saudi Arabia you may have options from Riyadh, Jeddah or Dammam. For example, <a href="../flights/ruh-to-isb.html">Riyadh to Islamabad</a> is a popular choice for families in the central region.</li>
<li>Check your employer's leave dates before you book, as public holiday dates may only be announced close to Eid.</li>
</ul>
<h2>At the airport</h2>
<p>Airports can be crowded during Ramadan, especially in the evenings and in the days before Eid. Arrive with plenty of time, check your baggage allowance carefully if you are bringing gifts and food, and keep your documents easy to reach. Being patient and prepared makes the whole journey calmer for you and the people travelling with you.</p>
<p>When you are ready, compare fares on a few dates and airports to find the best option for your Ramadan or Eid trip.</p>
""",
        "faq": [
            ("Are flights more expensive during Ramadan?", "Demand often rises during Ramadan, especially in the last ten days before Eid, so fares on popular dates can go up. Searching early and comparing several dates usually helps you find a better price."),
            ("Do airlines serve iftar on board?", "Some airlines offer dates or a snack at iftar time, but this depends on the airline and the flight. It is a good idea to carry your own dates and water in your hand luggage."),
            ("Should I book my Eid flight before the date is confirmed?", "Because Eid depends on the moon sighting, many travellers book a flexible fare or choose dates with some margin. Read the change rules before you pay, and book your return to the Gulf early as those flights fill quickly."),
        ],
    },
    {
        "slug": "flying-with-elderly-parents-pakistan-gulf",
        "title": "Flying with Elderly Parents Between Pakistan and the Gulf",
        "desc": "Practical tips for bringing elderly parents from Pakistan to the UAE or Saudi Arabia, or taking them home: booking, wheelchair help, seats, medicines and arrival.",
        "body": """
<p>Many families in the UAE, Saudi Arabia and Qatar bring their parents from Pakistan for a long visit, for Umrah, or simply to spend Eid together. For older travellers, a short flight can still feel long and tiring. A little planning makes the whole journey calmer for them and for you.</p>
<h2>Choose the simplest route</h2>
<p>For elderly passengers, a non-stop flight is almost always worth it, even if a connecting fare looks slightly cheaper. A change of plane means more walking, more queues and more chances for something to go wrong. Pick the airport closest to your parents' home in Pakistan, and the airport closest to where you live in the Gulf, so the road journey at each end is short too. For example, families in Lahore heading to Dubai can compare direct <a href="../flights/lhe-to-dxb.html">Lahore to Dubai flights</a>, and families in Qatar can look at <a href="../flights/lhe-to-doh.html">Lahore to Doha flights</a>.</p>
<h2>Pick a sensible flight time</h2>
<p>Very early morning and late-night departures are common on Pakistan–Gulf routes. They can be cheap, but they also mean leaving home in the middle of the night. If your parents tire easily, a daytime flight is often the kinder choice, even if it costs a little more. Also think about who will collect them on arrival and when you can get to the airport after work.</p>
<h2>Book wheelchair or mobility help early</h2>
<p>Most airlines offer free assistance for passengers who find long walks or stairs difficult. This can include a wheelchair from check-in to the aircraft door and help through immigration at the other end. Request it when you book, or contact the airline at least a couple of days before departure, and mention it again at check-in. Even parents who walk well at home can find large airports tiring, so it is worth asking.</p>
<h2>Seats, bags and comfort</h2>
<ul>
<li><strong>Seats:</strong> An aisle seat makes it easier to stand up and reach the washroom. If you are travelling with them, try to select seats together in advance.</li>
<li><strong>Hand luggage:</strong> Keep it light. A small bag with medicines, documents, a shawl and a water bottle (filled after security) is enough.</li>
<li><strong>Checked bags:</strong> Parents often carry gifts and food for the family. Check the baggage allowance on the ticket and weigh bags at home to avoid trouble at the counter.</li>
<li><strong>Comfort:</strong> Loose clothes, comfortable shoes and a light jacket help, as cabins can feel cold.</li>
</ul>
<h2>Medicines and documents</h2>
<p>Pack all regular medicines in hand luggage, in their original packaging, with a copy of the prescription. Rules about which medicines can be brought into the UAE, Saudi Arabia and Qatar are strict and can change, so check the official guidance for the country they are flying to before you pack. Keep passports, visas, tickets and any insurance papers together in one folder, and give your parents a written card with your phone number and address in case they need help.</p>
<h2>Plan the arrival</h2>
<p>Share the flight number with the person collecting them and track the flight on the day. Tell your parents exactly where you will meet them, such as the arrivals hall exit, so they do not have to search. If they are flying back to Pakistan, arrange for a relative to meet them there too.</p>
<h2>Compare before you book</h2>
<p>Fares change with Eid, school holidays and the day of the week, so compare a few dates and airlines before booking. Our guide to <a href="direct-vs-connecting-flights-uae-to-pakistan.html">direct vs connecting flights</a> can help you weigh up the options, and you can compare live fares on any of our route pages.</p>
""",
        "faq": [
            ("Is wheelchair assistance free on flights between Pakistan and the Gulf?", "Most airlines provide mobility assistance at no extra charge, but you should request it in advance through the airline or your booking and confirm it again at check-in."),
            ("Can elderly parents carry their medicines on the flight?", "Yes, regular medicines are usually carried in hand luggage with a prescription. Some medicines are restricted in Gulf countries, so check the official rules of the destination country before travelling."),
            ("Is a direct or connecting flight better for elderly travellers?", "A direct flight is usually better because it avoids changing planes, long walks between gates and extra waiting time, even if a connecting fare is slightly cheaper."),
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
  <nav><a href="{up}flights/index.html">Routes</a><a href="{up}guides/index.html">Travel guides</a><a href="{up}esim/index.html">Travel eSIM</a><a href="{up}about.html">About</a></nav>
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
      <a href="{up}flights/lhe-to-jed.html">Lahore to Jeddah</a>
      <a href="{up}esim/index.html">Travel eSIM guide</a></div>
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
    _esim_map = {"JED": "saudi-arabia", "RUH": "saudi-arabia", "IST": "turkey", "LHR": "united-kingdom", "MAN": "united-kingdom", "KUL": "malaysia", "BKK": "thailand"}
    esim_box = (f'<div class="cta"><strong>Stay connected in {tc}</strong><p>Get mobile data the moment you land with a travel eSIM. No SIM card or airport queue needed.</p><a class="btn" href="../esim/{_esim_map[t]}.html">Compare eSIM plans</a></div>' if t in _esim_map else "")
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
  {esim_box}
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
    <div class="why">{''.join(f'<a class="card" href="guides/{g["slug"]}.html"><h3>{e(g["title"])}</h3><p>{e(g["desc"])}</p></a>' for g in GUIDES[::-1][:3])}</div></section>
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

# ---------------------------------------------------------------- travel eSIM section
import urllib.parse as _up
def tp_link(campaign, program, url):
    return ("https://tp.media/r?campaign_id=%s&marker=816723&p=%s&trs=611432&u=%s"
            % (campaign, program, _up.quote(url, safe="")))

ESIM_BRANDS = {
    "airalo": {"name": "Airalo", "c": 541, "p": 8310, "home": "https://www.airalo.com",
               "pitch": "The largest eSIM store, with plans for 200+ countries and regions. A safe default for most trips.",
               "best": "Best all-rounder"},
    "yesim": {"name": "Yesim", "c": 224, "p": 5998, "home": "https://yesim.tech",
              "pitch": "Offers country, regional and unlimited-data plans, plus a pay-as-you-go option. Good for heavy data use and hotspot.",
              "best": "Best for heavy data"},
    "saily": {"name": "Saily", "c": 629, "p": 8979, "home": "https://saily.com",
              "pitch": "Made by Nord Security, the team behind NordVPN. One reusable eSIM you can top up for different countries.",
              "best": "Best for security-minded travellers"},
}

# slug: (name, intro, tips, airalo_url, yesim_url, related_route_slugs)
ESIM_DEST = {
    "saudi-arabia": ("Saudi Arabia", "Staying connected during Umrah, a family visit or a work trip to Saudi Arabia is much easier with an eSIM. You can set it up before you fly and have data as soon as you land in Jeddah, Madinah or Riyadh.",
        ["Install the eSIM before you leave home, while you have Wi-Fi.", "Data is very useful in Makkah and Madinah for maps, ride apps and staying in touch with your group.", "Keep your home SIM active for calls and bank messages if your phone supports two SIMs."],
        "https://www.airalo.com/saudi-arabia-esim", "https://yesim.tech/country/saudi-arabia/", ["lhe-to-jed", "khi-to-jed", "dxb-to-jed"]),
    "turkey": ("Türkiye", "Türkiye is one of the most popular holiday destinations from the UAE and Pakistan. An eSIM gives you mobile data from the moment you land in Istanbul, without hunting for a local SIM shop.",
        ["Buy a plan that covers your whole stay, as Istanbul trips often use lots of maps and translation data.", "If you visit several cities, check the plan covers the whole country.", "Hotspot lets you share data with family members."],
        "https://www.airalo.com/turkey-esim", "https://yesim.tech/country/turkey/", ["dxb-to-ist"]),
    "united-kingdom": ("United Kingdom", "Visiting family, studying or travelling for work in the UK? An eSIM gives you data on arrival at Heathrow or Manchester, so you can order a taxi or message family straight away.",
        ["Install the eSIM at home and switch it on when you land.", "For longer stays such as studies, compare eSIM plans with a local monthly SIM.", "Check that your phone is unlocked before you buy."],
        "https://www.airalo.com/united-kingdom-esim", "https://yesim.tech/country/united-kingdom/", ["dxb-to-lhr", "dxb-to-man"]),
    "malaysia": ("Malaysia", "From Kuala Lumpur to Langkawi, an eSIM keeps you online across Malaysia for maps, ride-hailing and staying in touch with home.",
        ["Ride-hailing apps are widely used in Malaysia, so mobile data on arrival is very useful.", "Choose a plan with enough data for navigation and video calls.", "Regional Asia plans can be handy if you also visit Singapore or Thailand."],
        "https://www.airalo.com/malaysia-esim", "https://yesim.tech/country/malaysia/", ["dxb-to-kul"]),
    "thailand": ("Thailand", "Thailand is a favourite holiday spot for UAE residents. An eSIM means you can get online at the airport in Bangkok or Phuket without queuing for a SIM card.",
        ["Install before you fly and turn on data roaming for the eSIM line when you land.", "Island hopping uses lots of maps and booking apps, so pick a plan with enough data.", "Consider a regional Asia plan if your trip covers several countries."],
        "https://www.airalo.com/thailand-esim", "https://yesim.tech/country/thailand/", ["dxb-to-bkk"]),
    "georgia": ("Georgia", "Tbilisi and Batumi are popular short breaks from the Gulf. With an eSIM you can navigate, book taxis and share photos from the moment you arrive.",
        ["Short trips usually need only a small data plan.", "Mountain areas may have weaker coverage, so download offline maps too.", "Check whether the plan includes hotspot if travelling as a family."],
        "https://www.airalo.com/georgia-esim", "https://yesim.tech/country/georgia/", []),
    "azerbaijan": ("Azerbaijan", "Baku is a popular city break from the UAE. An eSIM gives you instant data for maps, ride apps and translation.",
        ["Install the eSIM before your flight while on home Wi-Fi.", "A small plan is usually enough for a long weekend.", "Keep a screenshot of your hotel address in case you lose signal."],
        "https://www.airalo.com/azerbaijan-esim", "https://yesim.tech/country/azerbaijan/", []),
    "egypt": ("Egypt", "Whether you are visiting Cairo, the pyramids or the Red Sea coast, an eSIM keeps you connected without needing a local SIM.",
        ["Choose a plan that covers your whole trip, including any Nile or Red Sea excursions.", "Download offline maps for areas with weaker signal.", "Check that your phone is unlocked and supports eSIM before buying."],
        "https://www.airalo.com/egypt-esim", "https://yesim.tech/country/egypt/", []),
    "europe": ("Europe", "Touring several European countries? A regional Europe eSIM covers many countries with one plan, so you do not need a new SIM at every border.",
        ["Check the list of countries included in the regional plan before you buy.", "Switzerland and the UK are not included in every Europe plan, so check if they are on your route.", "For a single-country trip, a country plan can be better value."],
        "https://www.airalo.com/europe-esim", "https://yesim.tech", ["dxb-to-lhr"]),
}

ESIM_FAQ = [
    ("What is a travel eSIM?", "An eSIM is a digital SIM built into your phone. You buy a data plan online, scan a QR code or install it through an app, and get mobile data abroad without a physical SIM card."),
    ("Does my phone support eSIM?", "Most recent iPhones and many recent Samsung, Google Pixel and other Android phones support eSIM. The phone must also be unlocked. Check your phone's settings or the eSIM provider's compatibility list before buying."),
    ("Can I keep my home number while using an eSIM?", "On phones that support two SIMs at once, yes. You can keep your normal SIM for calls and messages and use the eSIM for data."),
    ("When should I install the eSIM?", "Install it before you travel, while you are on Wi-Fi, and switch it on when you land."),
]

def esim_cta(brand_key, url):
    br = ESIM_BRANDS[brand_key]
    return f'<a class="btn" href="{e(tp_link(br["c"], br["p"], url))}" target="_blank" rel="sponsored nofollow noopener">See {br["name"]} plans</a>'

def esim_cards(up, dest=None):
    cards = []
    for k, br in ESIM_BRANDS.items():
        if dest:
            url = {"airalo": dest[3], "yesim": dest[4]}.get(k) or br["home"]
        else:
            url = br["home"]
        cards.append(f'<div class="card"><h3>{br["name"]}</h3><p class="small" style="margin:0 0 6px"><strong>{br["best"]}</strong></p><p>{e(br["pitch"])}</p><p style="margin-top:12px">{esim_cta(k, url)}</p></div>')
    return '<div class="why">' + "".join(cards) + "</div>"

DISCLOSURE = '<p class="small">We may earn a commission if you buy a plan through these links, at no extra cost to you. Plans, coverage and prices are set by each provider and can change.</p>'

# hub
hub_path = "esim/index.html"
dest_links = "".join(f'<a class="route" href="{slug}.html"><div class="r">{e(v[0])} eSIM</div><div class="c">Travel data for {e(v[0])}</div><div class="go">See options →</div></a>' for slug, v in ESIM_DEST.items())
hub_body = f"""
<div class="hero small"><div class="wrap">
  <p class="crumbs"><a href="../index.html">Home</a> › Travel eSIM</p>
  <h1>Travel eSIM: stay connected abroad without a SIM card</h1>
  <p>Get mobile data the moment you land. Compare trusted eSIM providers and pick the right plan for your trip.</p>
</div></div>
<main class="wrap content">
  <section><h2>Compare eSIM providers</h2>{esim_cards("../")}{DISCLOSURE}</section>
  <section><h2>Choose your destination</h2><div class="routes">{dest_links}</div></section>
  <section class="article"><h2>How a travel eSIM works</h2>
    <ol><li>Check your phone supports eSIM and is unlocked.</li>
    <li>Choose a plan for your destination and buy it online.</li>
    <li>Install it on Wi-Fi before you travel, using the QR code or the provider's app.</li>
    <li>When you land, switch on the eSIM line and turn on data roaming for it.</li></ol>
    <h2>eSIM or local SIM?</h2>
    <p>An eSIM is quicker: no shop, no queue and no swapping cards. A local SIM can sometimes be cheaper for long stays. For most short trips and holidays, an eSIM is the easiest choice.</p>
  </section>
  {faq_html(ESIM_FAQ)}
</main>
"""
write(hub_path, head("Travel eSIM Guide: Compare Airalo, Yesim and Saily | " + SITE,
                     "Compare travel eSIM providers Airalo, Yesim and Saily. Get mobile data abroad without a SIM card, for Saudi Arabia, Türkiye, the UK, Europe and more.",
                     hub_path, [faq_schema(ESIM_FAQ), crumbs_schema([("Home", ""), ("Travel eSIM", hub_path)])], 1) + hub_body + foot(1))
urls.append(hub_path)

for slug, d in ESIM_DEST.items():
    name, intro, tips, a_url, y_url, rel = d
    path = f"esim/{slug}.html"
    faqs = [
        (f"Can I use an eSIM in {name}?", f"Yes. Airalo, Yesim and Saily all sell plans that work in {name}, provided your phone supports eSIM and is unlocked."),
        (f"When should I buy my {name} eSIM?", "Buy and install it a day or two before you travel, while on Wi-Fi, then switch it on when you land."),
    ]
    rel_html = ""
    if rel:
        rel_html = '<section><h2>Flights</h2><div class="routes">' + "".join(route_card(*s.upper().split("-TO-"), up="../") for s in rel) + "</div></section>"
    body = f"""
<div class="hero small"><div class="wrap">
  <p class="crumbs"><a href="../index.html">Home</a> › <a href="index.html">Travel eSIM</a> › {e(name)}</p>
  <h1>Best eSIM for {e(name)}</h1>
  <p>{e(intro)}</p>
</div></div>
<main class="wrap content">
  <section><h2>{e(name)} eSIM options</h2>{esim_cards("../", d)}{DISCLOSURE}</section>
  <section class="article"><h2>Tips for using an eSIM in {e(name)}</h2><ul>{"".join(f"<li>{e(t)}</li>" for t in tips)}</ul></section>
  {rel_html}
  {faq_html(faqs)}
</main>
"""
    write(path, head(f"Best eSIM for {name}: Travel Data Plans Compared | {SITE}",
                     f"Compare eSIM plans for {name} from Airalo, Yesim and Saily. Get mobile data on arrival without a local SIM card.",
                     path, [faq_schema(faqs), crumbs_schema([("Home", ""), ("Travel eSIM", hub_path), (name, path)])], 1) + body + foot(1))
    urls.append(path)

# Sitemap + robots
sm = "\n".join(f"  <url><loc>{BASE}/{'' if u=='index.html' else u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}\n</urlset>\n')
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
write(".nojekyll", "")
# Google Search Console ownership file (do not remove)
write("google49398e4390b109ee.html", "google-site-verification: google49398e4390b109ee.html")

print(f"Built {len(urls)} pages into {OUT} for {BASE}")
