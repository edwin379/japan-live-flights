"""Fetch JAL + ANA realtime departure/arrival info from ODPT and write site/data.json.
Runs in GitHub Actions every 5 min. Token comes from the ODPT_TOKEN secret."""
import os, json, datetime, requests

TOKEN = os.environ["ODPT_TOKEN"]
BASE = "https://api.odpt.org/api/v4/"
OPERATORS = ["JAL", "ANA"]
JST = datetime.timezone(datetime.timedelta(hours=9))
AIRPORTS = json.load(open("site/airports.json", encoding="utf-8"))


def get(kind, op):
    try:
        r = requests.get(BASE + kind, params={"odpt:operator": f"odpt.Operator:{op}",
                                              "acl:consumerKey": TOKEN}, timeout=60)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"[warn] {kind} {op}: {e}")
        return []


def code(v):
    if isinstance(v, list):
        v = v[0] if v else ""
    return (v or "").split(":")[-1].split(".")[-1]


def last(v):
    return (v or "").split(":")[-1].split(".")[-1] if v else None


def flight_no(rec):
    fn = rec.get("odpt:flightNumber")
    return fn[0] if isinstance(fn, list) and fn else fn


flights = {}
for op in OPERATORS:
    for d in get("odpt:FlightInformationDeparture", op):
        fn = flight_no(d)
        if not fn:
            continue
        f = flights.setdefault(fn, {"id": fn, "op": op})
        f.update({
            "from": code(d.get("odpt:departureAirport")),
            "to": code(d.get("odpt:destinationAirport")),
            "depS": d.get("odpt:scheduledDepartureTime"),
            "depE": d.get("odpt:estimatedDepartureTime"),
            "depA": d.get("odpt:actualDepartureTime"),
            "depStatus": last(d.get("odpt:flightStatus")),
            "gate": d.get("odpt:departureGate"),
        })
    for a in get("odpt:FlightInformationArrival", op):
        fn = flight_no(a)
        if not fn:
            continue
        f = flights.setdefault(fn, {"id": fn, "op": op})
        f.setdefault("from", code(a.get("odpt:originAirport")))
        f.setdefault("to", code(a.get("odpt:arrivalAirport")))
        f.update({
            "arrS": a.get("odpt:scheduledArrivalTime"),
            "arrE": a.get("odpt:estimatedArrivalTime"),
            "arrA": a.get("odpt:actualArrivalTime"),
            "arrStatus": last(a.get("odpt:flightStatus")),
        })

domestic = [f for f in flights.values()
            if f.get("from") in AIRPORTS and f.get("to") in AIRPORTS and f["from"] != f["to"]]
out = {
    "updated": datetime.datetime.now(JST).isoformat(timespec="seconds"),
    "total_records": len(flights),
    "flights": [{k: v for k, v in f.items() if v not in (None, "")} for f in domestic],
}
os.makedirs("site", exist_ok=True)
json.dump(out, open("site/data.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(f"{len(domestic)} domestic flights written ({len(flights)} total records)")
