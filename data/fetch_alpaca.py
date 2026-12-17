"""Download SPY 1-minute bars (SIP, raw prices, all sessions) and daily bars from Alpaca.

Keys are read from ~/astra-data/alpaca.env (never from this repo). Output: one gzip CSV per
month in <out>/1min/ and <out>/daily.csv. Resumable: finished months are skipped.
Usage: python3 fetch_alpaca.py <out_dir> [start YYYY-MM] [end YYYY-MM]
"""
import csv, gzip, json, os, sys, time, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone

BASE = "https://data.alpaca.markets/v2/stocks/SPY/bars"


def keys(path):
    env = {}
    for line in open(path):
        if "=" in line:
            k, v = line.strip().split("=", 1)
            env[k] = v
    return env["APCA_API_KEY_ID"], env["APCA_API_SECRET_KEY"]


def get(params, kid, sec):
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"APCA-API-KEY-ID": kid, "APCA-API-SECRET-KEY": sec})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(15)
                continue
            raise
        except Exception:
            time.sleep(5)
    raise RuntimeError("failed: " + url)


def fetch(timeframe, start, end, kid, sec):
    out, tok = [], None
    while True:
        p = {"timeframe": timeframe, "start": start, "end": end, "feed": "sip",
             "adjustment": "raw", "limit": 10000}
        if tok:
            p["page_token"] = tok
        j = get(p, kid, sec)
        out += j.get("bars") or []
        tok = j.get("next_page_token")
        time.sleep(0.35)  # stay well under 200 requests/minute
        if not tok:
            return out


def main():
    out = sys.argv[1]
    s = sys.argv[2] if len(sys.argv) > 2 else "2021-06"
    e = sys.argv[3] if len(sys.argv) > 3 else date.today().strftime("%Y-%m")
    kid, sec = keys(os.path.expanduser(os.environ.get("ALPACA_ENV", os.path.join(out, "alpaca.env"))))
    os.makedirs(os.path.join(out, "1min"), exist_ok=True)
    now = datetime.now(timezone.utc) - timedelta(minutes=20)  # free plan: no SIP in the last 15 min
    y, m = map(int, s.split("-"))
    ey, em = map(int, e.split("-"))
    while (y, m) <= (ey, em):
        f = os.path.join(out, "1min", f"SPY_{y:04d}-{m:02d}.csv.gz")
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        a = datetime(y, m, 1, tzinfo=timezone.utc)
        b = min(datetime(ny, nm, 1, tzinfo=timezone.utc), now)
        complete = b < now
        if not (os.path.exists(f) and complete):
            bars = fetch("1Min", a.isoformat(), b.isoformat(), kid, sec)
            tmp = f + ".part"
            with gzip.open(tmp, "wt", newline="") as g:
                w = csv.writer(g)
                w.writerow(["t", "o", "h", "l", "c", "v", "n", "vw"])
                for x in bars:
                    w.writerow([x["t"], x["o"], x["h"], x["l"], x["c"], x["v"], x.get("n"), x.get("vw")])
            os.replace(tmp, f)
            print(f"{y}-{m:02d}: {len(bars)} bars", flush=True)
        y, m = ny, nm
    d = fetch("1Day", f"{s}-01T00:00:00Z", now.isoformat(), kid, sec)
    with open(os.path.join(out, "daily.csv"), "w", newline="") as g:
        w = csv.writer(g)
        w.writerow(["t", "o", "h", "l", "c", "v", "n", "vw"])
        for x in d:
            w.writerow([x["t"], x["o"], x["h"], x["l"], x["c"], x["v"], x.get("n"), x.get("vw")])
    print(f"daily: {len(d)} bars", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
