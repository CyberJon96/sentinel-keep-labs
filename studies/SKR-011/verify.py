"""Check the published extract and arithmetic, without any network requests."""
import json
from pathlib import Path

d = json.loads(Path(__file__).with_name("SKR-011-Methods.json").read_text(encoding="utf-8"))
t = d["treasury"]
assert t["opening"] + t["receipts"] + t["other_net"] - t["wages"] - t["orders"] - t["relief_gross"] == t["closing"] == 185
g = d["governance"]
end, death = d["window"]["through_tick"], g["death_tick"]
assert end - death == 1550
arc = d["archive"]
assert [a[0] for a in arc] == list(range(1,175))
assert sum(a[2] == "Astrid" for a in arc if a[1] <= death) == 64
assert [a[0] for a in arc if a[1] > death] == [173,174]
assert death - max(a[1] for a in arc if a[1] < death) == 583
assert [(a["recipient"],a["gross"]) for a in g["subsequent_meal_handoffs"] if death < a["tick"] <= end] == [("Runa",5),("Idun",6)]
p = d["population"]
assert p["founders"] + p["matured_children"] + p["arrivals"] - len(p["old_age_deaths"]) == p["living_adults"] == 12
o = d["outcomes"]
assert round(100 * o["engine_accepted"]/o["received"],1) == 87.8
print("12 adults, 2 documented meal handoffs during the vacancy, 185 coins in treasury.")
