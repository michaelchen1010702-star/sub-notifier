import json, os, time, urllib.parse, urllib.request
from pathlib import Path

def get_channel():
    q = urllib.parse.urlencode({"part": "snippet,statistics",
        "forHandle": os.environ["TRACK_CHANNEL"], "key": os.environ["YOUTUBE_API_KEY"]})
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/channels?" + q, timeout=20) as r:
        return json.load(r)["items"][0]

def notify(text):
    req = urllib.request.Request(os.environ["DISCORD_WEBHOOK_URL"],
        data=json.dumps({"content": text}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "yt-sub-notifier"})
    urllib.request.urlopen(req, timeout=20).close()

def main(path=Path("state.json")):
    ch = get_channel()
    count = int(ch["statistics"]["subscriberCount"])
    name = ch["snippet"]["title"]
    step = int(os.getenv("TRACK_EVERY") or 100)
    reached = count // step * step
    state = json.loads(path.read_text()) if path.exists() else {}
    key = f'{ch["id"]}:{step}'
    if state.get("key") != key:
        notify(f"📡 Tracking **{name}** ({count:,} subs), alerting every {step:,}.")
        state = {"key": key, "last": reached}
    elif reached > state["last"]:
        who = os.getenv("NOTIFY_USER_ID")
        ping = f"<@{who}> " if who else ""
        notify(f"🎉 {ping}**{name}** passed **{reached:,}** subscribers! (now {count:,})")
        state["last"] = reached
    state["month"] = time.strftime("%Y-%m")  # monthly commit keeps the schedule enabled
    path.write_text(json.dumps(state))

if __name__ == "__main__":
    main()
