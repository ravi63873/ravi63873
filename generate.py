"""Builds profile-alive.svg from real GitHub contribution data. Stdlib only."""
import json, os, urllib.request
from datetime import datetime, timezone

USER = os.environ.get("GH_USER", "ravi63873")
TOKEN = os.environ["GITHUB_TOKEN"]
WEEKS = 22

QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount date}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}"},
    )
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]][-WEEKS:]
    for w in weeks:
        w += [0] * (7 - len(w))
    return weeks, cal["totalContributions"]

def streaks(flat):
    best = cur = 0
    for c in flat:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    now = 0
    for c in reversed(flat):
        if not c:
            break
        now += 1
    return best, now

def lvl(c):
    return 0 if c == 0 else 1 if c < 2 else 2 if c < 4 else 3 if c < 6 else 4

def build(weeks, total):
    flat = [c for w in weeks for c in w]
    best, now = streaks(flat)
    empty = flat.count(0)
    W, H = 900, 440
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">',
         '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#1b1f3a"/></linearGradient>'
         '<linearGradient id="pn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#161b22"/><stop offset="1" stop-color="#0f1320"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>',
         f'<text x="30" y="44" fill="#e6edf3" font-size="22" font-weight="600">{USER}</text>',
         f'<text x="30" y="66" fill="#8b949e" font-size="13">Updated daily by GitHub Actions - last run {datetime.now(timezone.utc):%Y-%m-%d} UTC</text>',
         '<rect x="24" y="84" width="560" height="260" rx="14" fill="url(#pn)" stroke="#30363d"/>']
    cells = sorted(((w, d) for w in range(len(weeks)) for d in range(7)), key=lambda t: t[0] + t[1])
    tops = ['#21262d', '#0e4429', '#006d32', '#26a641', '#39d353']
    lefts = ['#161b22', '#0a3320', '#005226', '#1d7f32', '#2ba742']
    rights = ['#10141a', '#08281a', '#003d1c', '#176628', '#22883a']
    for w, d in cells:
        c = weeks[w][d]
        x = 190 + (w - d) * 11
        y = 150 + (w + d) * 5.5
        h = 3 + min(c, 15) * 5
        k = lvl(c)
        o.append(f'<polygon points="{x},{y-h} {x+11},{y-h+5.5} {x},{y-h+11} {x-11},{y-h+5.5}" fill="{tops[k]}"/>')
        o.append(f'<polygon points="{x-11},{y-h+5.5} {x},{y-h+11} {x},{y+11} {x-11},{y+5.5}" fill="{lefts[k]}"/>')
        o.append(f'<polygon points="{x+11},{y-h+5.5} {x},{y-h+11} {x},{y+11} {x+11},{y+5.5}" fill="{rights[k]}"/>')
    o.append('<rect x="604" y="84" width="272" height="260" rx="14" fill="url(#pn)" stroke="#30363d"/>')
    for i, (k, v) in enumerate([("Contributions (year)", total), ("Longest streak", best), ("Current streak", now), ("Empty days", empty)]):
        y = 130 + i * 58
        o.append(f'<text x="628" y="{y}" fill="#8b949e" font-size="13">{k}</text>')
        o.append(f'<text x="628" y="{y+28}" fill="#39d353" font-size="26" font-weight="600">{v}</text>')
    o.append('<rect x="24" y="362" width="852" height="54" rx="14" fill="url(#pn)" stroke="#30363d"/>')
    last = [c for w in weeks[-14:] for c in w]
    n = len(last); x0 = 44; step = 812 / n; dur = 10
    for i, c in enumerate(last):
        cx = x0 + i * step + 6
        if c == 0:
            t = i / n
            o.append(f'<circle cx="{cx}" cy="389" r="4" fill="#58a6ff"><animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;{max(t-0.01,0):.3f};{min(t+0.01,0.99):.3f};1"/></circle>')
        else:
            o.append(f'<rect x="{cx-5}" y="384" width="10" height="10" rx="2" fill="#26a641"/>')
    o.append('<g><path d="M0,0 C6,-9 18,-9 26,0 C18,9 6,9 0,0 Z M26,0 L36,-7 L36,7 Z" fill="#f0883e"/><circle cx="7" cy="-2" r="1.6" fill="#0d1117"/>'
             f'<animateTransform attributeName="transform" type="translate" dur="{dur}s" repeatCount="indefinite" values="34,389;{x0+n*step-10},389;34,389" keyTimes="0;0.95;1"/></g>')
    o.append('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    weeks, total = fetch()
    open("profile-alive.svg", "w").write(build(weeks, total))
    print("wrote profile-alive.svg", total)
