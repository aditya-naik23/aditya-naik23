import json, os, random, datetime as dt, urllib.request

USER = "aditya-naik23"

def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:  # local preview only: fake data
        start = dt.date.today() - dt.timedelta(days=370)
        start -= dt.timedelta(days=(start.weekday() + 1) % 7)
        days = [(start + dt.timedelta(i)).isoformat() for i in range((dt.date.today() - start).days + 1)]
        return [[{"date": d, "contributionCount": random.choice([0, 0, 1, 2, 4, 7, 12])} for d in days[i:i+7]]
                for i in range(0, len(days), 7)], True
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}' % USER
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
                                 {"Authorization": "bearer " + token})
    r = json.load(urllib.request.urlopen(req))
    weeks = r["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [w["contributionDays"] for w in weeks], False

def P(x, y, z=0):
    return f"{150+(x-y)*14:.1f},{130+(x+y)*7-z:.1f}"

def poly(pts, fill):
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'

def road(y, reverse, n):
    out = poly([P(-1, y-.8), P(54, y-.8), P(54, y+.8), P(-1, y+.8)], "#1b2036")
    out += f'<path d="M{P(-1,y)} L{P(54,y)}" stroke="#6b7194" stroke-dasharray="7 9" fill="none"/>'
    a, b = (P(54, y+.4), P(-1, y+.4)) if reverse else (P(-1, y-.4), P(54, y-.4))
    for i in range(n):
        dur = 11 + i % 3 * 2.5
        color = ["#ff5d73", "#ffd166", "#4cc9f0"][i % 3]
        out += (f'<g><ellipse rx="7" ry="4" fill="{color}"/><circle r="1.8" cy="-2" fill="#fff"/>'
                f'<animateMotion dur="{dur}s" begin="-{i*dur/n:.1f}s" repeatCount="indefinite" path="M{a} L{b}"/></g>')
    return out

def svg(weeks):
    total = sum(d["contributionCount"] for w in weeks for d in w)
    peak = max([d["contributionCount"] for w in weeks for d in w] + [1])
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 590">',
         '<rect width="940" height="590" rx="16" fill="#0d1026"/>',
         '<circle cx="840" cy="80" r="34" fill="#ffe9a8"/>']
    rnd = random.Random(7)
    o += [f'<circle cx="{rnd.randint(10,930)}" cy="{rnd.randint(10,220)}" r="1" fill="#fff"><animate attributeName="opacity" values="1;.2;1" dur="{rnd.randint(2,6)}s" repeatCount="indefinite"/></circle>' for _ in range(50)]
    o.append(road(-1.4, True, 5))
    cells = sorted(((x, y, d) for x, w in enumerate(weeks[:53]) for y, d in enumerate(w)), key=lambda c: c[0]+c[1])
    for x, y, d in cells:
        c = d["contributionCount"]
        h = 3 if c == 0 else 12 + 78 * (c / peak) ** .5
        top, left, right = ("#2a3050", "#1c2140", "#151933") if c == 0 else \
            [("#5eead4", "#27606b", "#1b4450"), ("#c084fc", "#55367f", "#3c265c")][c > peak/3]
        A, B, C = (x, y+.8), (x+.8, y+.8), (x+.8, y)
        g = poly([P(*A), P(*B), P(*B, h), P(*A, h)], left) + poly([P(*B), P(*C), P(*C, h), P(*B, h)], right)
        g += poly([P(x, y, h), P(*C, h), P(*B, h), P(*A, h)], top)
        if c:
            g += f'<path d="M{P(x+.4,y+.8,5)} L{P(x+.4,y+.8,h-4)}" stroke="#ffe9a8" stroke-width="2" stroke-dasharray="2 5"/>'
            g += (f'<animateTransform attributeName="transform" type="translate" values="0 {h*.6:.0f};0 -7;0 3;0 -1;0 0" '
                  f'dur="1.4s" begin="{x*.03:.2f}s"/>')
        o.append(f"<g>{g}</g>")
    o.append(road(8.4, False, 7))
    o.append(f'<g font-family="Verdana,sans-serif" fill="#fff"><text x="32" y="525" font-size="38" font-weight="bold">{total:,}</text>'
             '<text x="32" y="550" font-size="15">contributions built this city in the past year</text></g></svg>')
    return "".join(o)

weeks, demo = fetch()
open("city.svg", "w").write(svg(weeks))
json.dump({"demo": demo, "weeks": weeks}, open("data.json", "w"))
