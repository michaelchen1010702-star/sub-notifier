import json, os, time, urllib.parse, urllib.request
from pathlib import Path

def get_channel():
    q = urllib.parse.urlencode({"part": "snippet,statistics",
        "forHandle": os.environ["TRACK_CHANNEL"], "key": os.environ["YOUTUBE_API_KEY"]})
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/channels?" + q, timeout=20) as r:
        return json.load(r)["items"][0]

def notify(ch, title, count, step, color, ping=False):
    sn = ch["snippet"]
    goal = count // step * step + step
    embed = {
        "title": title,
        "color": color,
        "author": {"name": sn["title"], "url": "https://www.youtube.com/channel/" + ch["id"]},
        "fields": [
            {"name": "👥 Subscribers", "value": f"**{count:,}**", "inline": True},
            {"name": "🎯 Next goal", "value": f"**{goal:,}**", "inline": True},
            {"name": "📈 To go", "value": f"**{goal - count:,}**", "inline": True},
        ],
        "footer": {"text": f"Alerts every {step:,} subs"},
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    icon = sn.get("thumbnails", {}).get("default", {}).get("url")
    if icon:
        embed["thumbnail"] = {"url": icon}
        embed["author"]["icon_url"] = icon
    body = {"username": "Sub Notifier", "embeds": [embed], "allowed_mentions": {"parse": []}}
    who = (os.getenv("NOTIFY_USER_ID") or "").strip()
    if ping and who.isdigit():
        body["content"] = f"<@{who}>"
        body["allowed_mentions"] = {"users": [who]}
    req = urllib.request.Request(os.environ["DISCORD_WEBHOOK_URL"],
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "yt-sub-notifier"})
    urllib.request.urlopen(req, timeout=20).close()

def main(path=Path("state.json")):
    ch = get_channel()
    count = int(ch["statistics"]["subscriberCount"])
    step = int(os.getenv("TRACK_EVERY") or 100)
    reached = count // step * step
    state = json.loads(path.read_text()) if path.exists() else {}
    key = f'{ch["id"]}:{step}'
    if state.get("key") != key:
        notify(ch, "📡 Now tracking", count, step, 0x5865F2)
        state = {"key": key, "last": reached}
    elif reached > state["last"]:
        notify(ch, f"🎉 {reached:,} subscribers reached!", count, step, 0xFF0000, ping=True)
        state["last"] = reached
    state["month"] = time.strftime("%Y-%m")  # monthly commit keeps the schedule enabled
    path.write_text(json.dumps(state))

if __name__ == "__main__":
    main()
