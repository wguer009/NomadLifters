"""Shared vocabulary for the NLTK and spaCy parts (owner: meta-agent; used by nltk-expert, spacy-expert, pyodide-engineer).

Pure Python, no imports beyond the standard library, so the browser (Pyodide) can load it too.
"""

# Canonical amenity name -> phrases that mean it (lowercase; matched on tokens/lemmas).
AMENITIES = {
    "showers": ["shower", "showers", "locker room shower"],
    "lockers": ["locker", "lockers", "locker room", "locker rooms"],
    "towels": ["towel", "towels", "towel service"],
    "sauna": ["sauna", "saunas", "infrared sauna"],
    "steam room": ["steam room", "steam rooms"],
    "cold plunge": ["cold plunge", "ice bath", "cold tub"],
    "pool": ["pool", "pools", "lap pool", "swimming pool"],
    "hot tub": ["hot tub", "whirlpool", "jacuzzi", "spa tub"],
    "free weights": ["free weights", "free weight", "dumbbell", "dumbbells", "barbell", "barbells", "kettlebell", "kettlebells"],
    "squat racks": ["squat rack", "squat racks", "power rack", "power racks", "half rack", "half racks", "squat rig"],
    "platforms": ["lifting platform", "lifting platforms", "olympic platforms", "olympic platform", "deadlift platform"],
    "cardio": ["cardio", "treadmill", "treadmills", "elliptical", "ellipticals", "stair climber", "stairmaster", "rower", "rowers", "assault bike", "spin bike"],
    "turf": ["turf", "sled track", "turf area"],
    "group classes": ["group class", "group classes", "group fitness", "fitness classes", "group training",
                      "class schedule", "class schedules", "bootcamp", "boot camp", "bootcamps"],
    "personal training": ["personal training", "personal trainer", "personal trainers", "private coaching",
                          "1:1 coaching", "one-on-one coaching", "one-on-one training", "private training",
                          "private lessons", "private sessions"],
    "24-hour access": ["24/7", "24 hours", "24-hour", "24 hour", "open 24"],
    "parking": ["parking", "free parking", "parking lot"],
    "wifi": ["wifi", "wi-fi"],
    "basketball court": ["basketball court", "basketball courts", "basketball gym", "full-court basketball",
                         "half-court basketball", "pickup basketball", "open basketball"],
    "tanning": ["tanning", "tanning bed", "tanning beds"],
    "childcare": ["childcare", "child care", "kids club", "kid's club", "kids klub", "kids zone", "kid zone",
                  "babysitting", "nursery"],
    "boxing": ["boxing", "boxing ring", "heavy bag", "heavy bags", "kickboxing", "mma", "muay thai"],
    "yoga": ["yoga", "pilates", "hot yoga"],
    "crossfit": ["crossfit", "wod"],
    "smoothie bar": ["smoothie", "smoothies", "juice bar", "smoothie bar"],
    "recovery": ["recovery room", "recovery zone", "recovery lounge", "recovery area", "recovery space",
                 "recovery spaces", "recovery studio", "recovery suite", "massage chair", "hydromassage",
                 "compression boots", "red light therapy", "cryotherapy", "contrast therapy"],
}

# Phrases that name a short-term pass (the thing a traveler buys).
PASS_TYPES = {
    "day pass": ["day pass", "day passes", "daily pass", "1-day pass", "one day pass", "one-day pass", "day rate", "daily rate", "day use",
                 "single visit", "1 visit", "one visit", "per visit", "single entry", "1 pass", "single pass"],
    "drop-in": ["drop-in", "drop in", "drop-ins", "drop ins", "walk-in", "walk in"],
    "guest pass": ["guest pass", "guest passes", "guest fee", "guest visit", "visitor pass", "visitor passes",
                   "visitor gym pass", "visitor gym passes", "tourist pass"],
    "week pass": ["week pass", "weekly pass", "7-day pass", "7 day pass", "one week pass"],
    "month pass": ["month pass", "monthly pass", "30-day pass", "30 day pass", "one month pass"],
    "class pack": ["class pack", "punch card", "punch pass", "single class", "intro class"],
    "free trial": ["free trial", "free day", "free pass", "free week", "trial pass"],
}

# A bare "class"/"classes" counts as the "group classes" amenity only next to one of these words
# ("yoga classes", "classes included", "class times"); a lone nav-bar "Classes" does not.
CLASS_CONTEXT_WORDS = {
    "group", "fitness", "yoga", "pilates", "boxing", "kickboxing", "spin", "spinning", "cycling", "cycle",
    "hiit", "zumba", "barre", "dance", "strength", "conditioning", "bootcamp", "trx", "martial", "arts",
    "mma", "muay", "jiu", "jitsu", "bjj", "aqua", "aerobics", "circuit", "kids", "climbing", "senior",
    "schedule", "schedules", "times", "timetable", "calendar", "included", "includes", "unlimited",
    "available", "offered", "daily", "weekly", "variety", "dozens", "hundreds", "every", "hourly",
    "conducts", "led", "taught", "offer", "offers", "host", "hosts",
}

# Words near a price that mean it is NOT a one-time day price.
RECURRING_PRICE_WORDS = {
    "month", "monthly", "mo", "/mo", "year", "yearly", "annual", "annually", "enrollment",
    "enrolment", "initiation", "membership", "biweekly", "bi-weekly", "per month", "/month",
}

# Gym style tags -> keywords (scored on NLTK tokens).
STYLE_KEYWORDS = {
    "powerlifting / strength": ["powerlifting", "strongman", "deadlift", "bench", "squat", "barbell", "strength", "platforms", "competition"],
    "crossfit / functional": ["crossfit", "wod", "functional", "metcon", "hiit", "bootcamp"],
    "bodybuilding": ["bodybuilding", "physique", "hypertrophy", "bodybuilder", "pump"],
    "big-box / all-round": ["cardio", "machines", "treadmills", "tanning", "childcare", "locations", "nationwide"],
    "boutique / classes": ["studio", "boutique", "classes", "instructor", "spin", "barre", "cycle"],
    "yoga / pilates": ["yoga", "pilates", "reformer", "mindfulness", "meditation"],
    "boxing / mma": ["boxing", "mma", "muay", "jiu", "jitsu", "kickboxing", "martial"],
    "olympic lifting": ["olympic", "weightlifting", "snatch", "jerk", "weightlifter"],
}

# Website boilerplate that would otherwise dominate word counts.
DOMAIN_STOPWORDS = {
    "gym", "gyms", "fitness", "club", "click", "cookie", "cookies", "privacy", "policy", "terms",
    "menu", "home", "page", "website", "site", "contact", "us", "learn", "read", "join", "sign",
    "log", "login", "email", "phone", "call", "fl", "florida", "miami", "orlando", "daytona", "beach",
    "inc", "llc", "copyright", "rights", "reserved", "javascript", "browser", "subscribe", "newsletter",
    "facebook", "instagram", "twitter", "youtube", "tiktok", "linkedin", "app", "download", "location",
    "locations", "find", "near", "get", "us", "one", "also", "may", "today", "new", "please", "view", "info",
    "submit", "per", "dollars", "mon", "tue", "wed", "thu", "fri", "sat", "sun", "am", "pm", "st", "ave", "blvd", "rd", "suite",
}

# Generic gym/sales words and street words that flood city-level counts (orchestrator, after first deploy).
DOMAIN_STOPWORDS |= {
    "pass", "passes", "membership", "memberships", "member", "members", 
    "road", "street", "drive", "avenue", "highway", "week", "month", "year",
    "price", "prices", "offer", "offers", "start", "started", "now", "visit", "workout", "workouts",
    "crunch", "planet", "anytime", "equinox", "orangetheory", "youfit", "amped", "lifetime", "life", "time",
    "schedule", "book", "online", "trial", "plan", "plans", "per", "every", "more", "best",
    "north", "south", "east", "west", "usd", "first", "available", "bring", "launching", "soon",
    "perk", "redeem", "availability", "confirmation", "code", "apple",
}
