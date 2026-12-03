"""Static network data and fare/time helpers.
Per route: stops (name, km from CBD), pace (minutes per km incl. stops), rate (KES per km),
headway (minutes between departures from the terminus)."""
ROUTES = {
    "thika": dict(name="Thika Superhighway (A2)", terminus="Thika", color="#e4572e", pace=2.0, rate=3.2, headway=15, stops=[
        ("Nairobi CBD", 0), ("Pangani", 4), ("Muthaiga", 7), ("Ruaraka", 9), ("Kasarani", 13),
        ("Githurai 45", 14), ("Kahawa Sukari / KU", 17), ("Ruiru", 23), ("Juja", 33), ("Thika", 42)]),
    "limuru": dict(name="Limuru Road", terminus="Limuru", color="#2a9d8f", pace=2.0, rate=3.2, headway=15, stops=[
        ("Nairobi CBD", 0), ("Parklands", 4), ("Gigiri", 11), ("Ruaka", 15),
        ("Banana", 20), ("Tigoni", 28), ("Limuru", 34)]),
    "nakuru": dict(name="Waiyaki Way / Nairobi-Nakuru Hwy (A104)", terminus="Nakuru", color="#c2185b", pace=1.2, rate=2.8, headway=30, stops=[
        ("Nairobi CBD", 0), ("Westlands", 5), ("Kangemi", 10), ("Uthiru", 14), ("Kinoo", 18),
        ("Kikuyu", 22), ("Limuru", 33), ("Rironi", 42), ("Mai Mahiu", 60), ("Naivasha", 90), ("Nakuru", 156)]),
    "langata": dict(name="Lang'ata / Magadi Road (C58)", terminus="Kajiado", color="#8d6e00", pace=1.5, rate=3.0, headway=20, stops=[
        ("Nairobi CBD", 0), ("Nyayo", 3), ("Wilson Airport", 7), ("Lang'ata", 10), ("Bomas", 13),
        ("Karen", 17), ("Ongata Rongai", 21), ("Kiserian", 28), ("Kajiado", 80)]),
    "ngong": dict(name="Ngong Road (C60)", terminus="Ngong", color="#6a4c93", pace=2.0, rate=3.2, headway=15, stops=[
        ("Nairobi CBD", 0), ("Kilimani", 4), ("Adams Arcade", 6), ("Dagoretti Corner", 9),
        ("Karen", 14), ("Bulbul", 18), ("Ngong", 22)]),
    "mombasa": dict(name="Mombasa Road (A8 / A104)", terminus="Mombasa", color="#1d70b8", pace=1.0, rate=2.4, headway=60, stops=[
        ("Nairobi CBD", 0), ("Nyayo", 3), ("South B / South C", 6), ("Industrial Area", 9),
        ("Imara Daima", 11), ("Cabanas / JKIA", 14), ("Syokimau", 22), ("Mlolongo", 24),
        ("Athi River", 30), ("Kitengela", 38), ("Mombasa", 485)]),
}

# Illustrative operators per corridor: (name, tier, fare multiplier). Edit freely.
SACCOS = {
    "thika":   [("Super Metro", "Standard", 1.0), ("Embassava", "Standard", 1.0), ("Forward Travelers", "Premium", 1.15)],
    "limuru":  [("Metro Trans", "Standard", 1.0), ("Citi Hoppa", "Standard", 1.0), ("Limuru Express", "Premium", 1.15)],
    "nakuru":  [("Super Metro", "Standard", 1.0), ("Mash Express", "Standard", 1.0), ("Easy Coach", "Premium", 1.15)],
    "langata": [("Metro Trans", "Standard", 1.0), ("Kenya Mpya", "Standard", 1.0), ("Magadi Road Express", "Premium", 1.15)],
    "ngong":   [("Metro Trans", "Standard", 1.0), ("Super Metro", "Standard", 1.0), ("Karen Express", "Premium", 1.15)],
    "mombasa": [("Mash Express", "Standard", 1.0), ("Crown Bus", "Standard", 1.0), ("Modern Coast", "Premium", 1.15)],
}

def sacco_mult(route, name):
    return next((m for n, _, m in SACCOS[route] if n == name), None)

def departures_for(route):
    return list(range(5 * 60, 22 * 60, ROUTES[route]["headway"]))   # minutes after midnight at the terminus

def minutes(route, km):
    return round(km * ROUTES[route]["pace"])

def stops_for(route, direction):
    s = ROUTES[route]["stops"]
    if direction == "to_cbd":
        total = s[-1][1]
        return [(n, total - km) for n, km in reversed(s)]
    return list(s)

def hhmm(m):
    return f"{(m % 1440) // 60:02d}:{m % 60:02d}" + (" (+1 day)" if m >= 1440 else "")

def level(load): return "light" if load < .5 else "moderate" if load < .8 else "busy"

def fare_for(route, km, load, mult=1.0):
    f = (30 + ROUTES[route]["rate"] * km) * mult
    if load > .85: f *= 1.10
    elif load < .35: f *= 0.95
    return int(5 * round(f / 5))
