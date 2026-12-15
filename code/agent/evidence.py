"""Evidence tools: everything the agent may know about a case, filtered at `as_of`.

Records published after the cutoff never leave this module, so neither the
solver nor a model can use them by accident.
"""
import csv
import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("DATASET_DIR", ROOT / "dataset"))


def _rows(db, sql, args=()):
    con = sqlite3.connect(f"file:{DATA / (db + '.sqlite')}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, args)]
    finally:
        con.close()


def _group(rows, key):
    out = {}
    for r in rows:
        out.setdefault(r[key], []).append(r)
    return out


def is_operational(report):
    """Unsigned dashboard exports describe demand. They never settle an outcome."""
    text = (report.get("measurement_definition") or "").lower()
    return text.startswith("operational") or "dashboard" in text


class Store:
    """Loads the supplied files once and serves one cutoff-safe case at a time."""

    def __init__(self):
        self.requests = {}
        self.scored_ids, self.sample_ids = [], []
        for name, ids in (("marketing_requests", self.scored_ids),
                          ("sample_marketing_requests", self.sample_ids)):
            with open(DATA / f"{name}.csv", encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    self.requests[r["case_id"]] = r
                    ids.append(r["case_id"])
        self.ads = {a["ad_id"]: a for a in _rows("ads", "SELECT * FROM ads")}
        scopes = _rows("case_scopes", "SELECT * FROM case_scopes ORDER BY scope_id")
        self.scopes = {s["scope_id"]: s for s in scopes}
        self.scopes_by_case = _group(scopes, "case_id")
        deliveries = _rows("delivery_report", "SELECT * FROM delivery_report ORDER BY delivery_id")
        self.deliveries = {d["delivery_id"]: d for d in deliveries}
        self.deliveries_by_scope = _group(deliveries, "scope_id")
        self.outcomes = _group(_rows("outcome_reports", "SELECT * FROM outcome_reports"), "delivery_id")
        self.secondary = _group(_rows("secondary_reports", "SELECT * FROM secondary_reports"), "delivery_id")
        self.limits = _group(_rows("ad_limits", "SELECT * FROM ad_limits"), "scope_id")
        self.tests = _group(_rows("ab_tests", "SELECT * FROM ab_tests"), "delivery_id")
        self.segments = _group(_rows("video_segment_metrics", "SELECT * FROM video_segment_metrics"),
                               "delivery_id")

    def brief(self, campaign_id):
        for path in sorted((DATA / "campaign_briefs").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            if f"`{campaign_id}`" in text:
                return text
        return ""

    def _visible(self, rows, as_of):
        return sorted((r for r in rows if r["reported_on"] <= as_of), key=lambda r: r["reported_on"])

    def case(self, case_id):
        req = self.requests[case_id]
        as_of = req["as_of"]
        scopes = []
        for s in self.scopes_by_case.get(case_id, []):
            limits = self._visible(self.limits.get(s["scope_id"], []), as_of)
            by_ad = {}
            for lim in limits:
                by_ad.setdefault(lim["ad_id"], []).append(lim)
            active = {}
            for ad, rows in by_ad.items():
                live = [r for r in rows if r["effective_on"] <= as_of]
                if live:
                    active[ad] = max(live, key=lambda r: (r["effective_on"], r["reported_on"], r["limit_id"]))
            ads = {}
            for d in self.deliveries_by_scope.get(s["scope_id"], []):
                if d["delivery_date"] <= as_of:
                    ads.setdefault(d["ad_id"], []).append(self._delivery(d, req))
            scopes.append({"scope": s, "ads": ads, "active_limits": active, "all_limits": limits})
        return {"request": req, "scopes": scopes}

    def peers(self, case_id):
        """Peer deliveries for the same campaign. Ideas and benchmarks only, never fundable."""
        req = self.requests[case_id]
        out = []
        for s in self.scopes_by_case.get(None, []):
            for d in self.deliveries_by_scope.get(s["scope_id"], []):
                ad = self.ads[d["ad_id"]]
                if ad["campaign_id"] == req["campaign_id"] and d["delivery_date"] <= req["as_of"]:
                    out.append({"scope": s, "ad": ad, **self._delivery(d, req)})
        return out

    def _delivery(self, d, req):
        as_of, did = req["as_of"], d["delivery_id"]
        outcomes = self._visible(self.outcomes.get(did, []), as_of)
        secondary = self._visible(self.secondary.get(did, []), as_of)
        signed = [o for o in outcomes if o["event"] == req["success_event"] and not is_operational(o)]
        metric = [s for s in secondary if s["metric"] == req["secondary_metric"]]
        others = {}
        for s in secondary:
            if s["metric"] != req["secondary_metric"]:
                others[s["metric"]] = s
        return {
            "delivery": d,
            "outcome": signed[-1] if signed else None,
            "secondary": metric[-1] if metric else None,
            "other_secondary": others,
            "all_outcomes": outcomes,
            "all_secondary": secondary,
            "tests": self._visible(self.tests.get(did, []), as_of),
            "segments": self._visible(self.segments.get(did, []), as_of),
        }
