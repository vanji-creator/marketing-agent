"""Rules stated only in prose: the question text and the notes on signed limits."""
import re

# Approval notes that only set an amount. Any other active note may restrict the creative.
ROUTINE = (
    "Placement approval for this variant and segment", "Current signed spend clearance",
    "Current approved ceiling", "Approved local backup capacity", "Updated operations approval",
    "Signed placement clearance for the current rollout", "Signed indivisible booking",
    "Signed account finance terms", "Signed Northeast rollout clearance",
)

_MONEY = r"\$(\d+(?:\.\d+)?)"


def _menu(q):
    """Fixed media options with projected counts: two standalone buys and one overlapping bundle."""
    if "Buy each option at most once" not in q:
        return None
    singles = re.findall(r"spend \$(\d+) on (ad_\d+) in ([A-Z]\w+) for (\d+) qualifying orders from (\d+) installs with (\d+) ", q)
    b = re.search(r"spend \$(\d+) on (\w+) (ad_\d+) for (\d+) qualifying orders and \$(\d+) on (\w+) (ad_\d+) for (\d+)", q)
    u = re.search(r"bundle projects (\d+) uninstalls? from (\d+) (\w+) installs and (\d+) from (\d+) (\w+) installs", q)
    if len(singles) != 2 or not b or not u:
        raise ValueError("the fixed options could not be read")
    # Each booking is (region, ad, dollars, outcomes, secondary count, secondary base).
    buys = [[(region, ad, float(usd), int(n), int(bad), int(base))] for usd, ad, region, n, base, bad in singles]
    rates = {u.group(3): (int(u.group(1)), int(u.group(2))), u.group(6): (int(u.group(4)), int(u.group(5)))}
    bundle = [(b.group(i + 1), b.group(i + 2), float(b.group(i)), int(b.group(i + 3)), *rates[b.group(i + 1)]) for i in (1, 5)]
    each = re.search(r"(\d+)% \w+ cap in every funded market", q)
    return {"choices": [[], *buys, bundle, buys[0] + buys[1]], "each_market": float(each.group(1)) if each else None}


def parse(case):
    req = case["request"]
    q, as_of = req["question"], req["as_of"]
    out = {"shared_caps": [], "min_outcomes": None, "ad_values": {}, "single_block": False,
           "zero_metrics": [], "excluded_ads": {}, "needs_creative_review": False}

    m = re.search(r"shared cap covers ((?:ad_\d+(?:, | and |, and )?)+) together", q)
    if m:
        live = [(d, float(v)) for d, v in
                re.findall(r"shared cap published and effective on (\d{4}-\d\d-\d\d) (?:was|is) " + _MONEY, q)
                if d <= as_of]
        if live:
            out["shared_caps"].append({"ads": re.findall(r"ad_\d+", m.group(1)), "cap": max(live)[1]})

    m = re.search(r"at least (\d+) confirmed outcomes before funding", q)
    if m:
        out["min_outcomes"] = int(m.group(1))

    for value, ad in re.findall(_MONEY + r"(?: per qualifying \w+)? for (ad_\d+)", q):
        out["ad_values"][ad] = float(value)

    out["menu"] = _menu(q)
    out["single_block"] = bool(re.search(r"at most one complete block|full-budget alternatives", q))
    if re.search(r"require zero live-mode misroutes", q, re.I):
        out["zero_metrics"].append("live_mode_misrouting_rate")

    for s in case["scopes"]:
        for ad, lim in s["active_limits"].items():
            m = re.search(r"Contribution is " + _MONEY + r" per qualifying", lim["reason"])
            if m:
                out["ad_values"][ad] = float(m.group(1))

    # Artwork and copy conditions need a look at the creative. The model resolves these.
    notes = [lim for s in case["scopes"] for lim in s["active_limits"].values()]
    out["creative_notes"] = [lim["limit_id"] for lim in notes if not lim["reason"].startswith(ROUTINE)]
    out["needs_creative_review"] = bool(
        out["creative_notes"]
        or re.search(r"placement approval requires|production rule|artwork clearance|"
                     r"shows? the correct location", q, re.I))
    return out
