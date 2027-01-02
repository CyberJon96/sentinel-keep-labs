"""Check the published extract and arithmetic, without any network requests."""
import json
from pathlib import Path

d = json.loads(Path(__file__).with_name("SKR-012-Methods.json").read_text(encoding="utf-8"))
w, h, z = d["window"], d["later_window"], d["final_rules"]
e = d["case_EXT1001"]
elapsed = w["minutes_per_shift"] * (e["first_available_turn_and_ack"] - e["arrival"])
assert sum(e["possible_points"].values()) == e["score"] == 100
assert e["meeting_minutes_from_arrival"] < elapsed == 45 <= e["ack_threshold_shifts"] * w["minutes_per_shift"]
assert h["through_shift"] - h["after_shift"] == 845
cases = h["consulting"]
assert len(set(c[0] for c in cases)) == 11
assert all(h["after_shift"] < c[1] <= h["through_shift"] for c in cases)
assert sum(c[2]=="Expired" for c in cases)==3 and sum(c[2]=="Open" for c in cases)==1
assert sum(c[3] is not None and c[3] <= h["through_shift"] for c in cases) * z["fee"] == 14700
ds = h["declines"]
assert (len(ds),len(set(a[4] for a in ds)),sum(a[2]!=None for a in ds),sum(a[3] for a in ds)) == (10,7,7,6)
cap = z["fee"]*w["shifts_per_day"]/z["minimum_shifts_per_standalone_inquiry"]
fixed = z["payroll_per_day"] + z["overhead_per_day"]
assert cap == 1050 and fixed - cap == 7800 and round(100*cap/fixed,1) == 11.9
assert round(d["records"][-1]["cash"]*5/z["cash_draw_last_five_closes"],1)==5.8
print("45 minutes to acknowledge, $14,700 collected, 11.9% maximum consulting coverage.")
