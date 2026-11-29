"""CBAM certificate arithmetic for goods from Egypt, on EU default values.

Same formula as the calculator on omarhamdy.com (CBAM product and CN code pages):

    certificates = max(0, tonnes x (default x (1 + mark-up) - benchmark_B x CBAM factor))

default      total default value, tCO2e per tonne: Implementing Regulation (EU) 2025/2621, Annex I,
             as replaced by Implementing Regulation (EU) 2026/1740 (column total_tco2e_per_t in data/).
mark-up      10% in 2026, 20% in 2027, 30% from 2028 for cement, iron and steel, aluminium and hydrogen;
             1% every year for fertilisers (2026/1740, Annex I).
benchmark_B  CBAM benchmark, Column B (used with default values), Implementing Regulation (EU) 2025/2620, Official Journal
             copy of 22 December 2025 (no amending act found on 29 November 2026; recital 10 foresees updated benchmarks for goods
             imported from 1 January 2027, and basis(year) says how firm each year is). The EU has set no values after 2030, so
             the latest published one is carried forward (the 2028-30 figure where given, else 2026-27), as on the site.
CBAM factor  Directive 2003/87/EC, Article 10a(1a); cross-sectoral correction factor 100% (Decision (EU) 2026/1862), 1 after 2030.

No price is assumed. Cost is certificates times the price you supply. No carbon price paid in Egypt is
deducted. Illustrative arithmetic on public figures, not legal or tax advice for any shipment.
"""
import csv, json, os

__version__ = "2026.11.29"

CBAM_FACTOR = {2026: 0.975, 2027: 0.95, 2028: 0.90, 2029: 0.775, 2030: 0.515,
               2031: 0.39, 2032: 0.265, 2033: 0.14, 2034: 0.0}

# Column B benchmarks, tCO2e per tonne: Implementing Regulation (EU) 2025/2620, Annex, point 5.3, Column B (used with
# default values), for the route that the default table gives for Egypt (Annex, point 5.1). One figure per CN line; a
# code that covers several CN8 rows is listed only when every row gives the same value (BENCHMARK_ROW says which).
# Rebar figures here are on the default only; the site models the steel precursor chain for actual data.
BENCHMARK_B = {
    "2523 10 00 10": 0.859, "2523 10 00 90": 0.666, "2523 21 00": 0.859, "2523 29 00": 0.666,
    "2814 10 00": 1.522, "2814 20 00": 0.457, "3102 10 12": 0.304, "3102 10 15": 0.503,
    "3102 10 19": 0.902, "3102 10 90": 0.882, "3102 21 00": 0.414, "3102 30 90": 0.767,
    "3102 40 10": 0.688, "3102 60 00": 0.633, "3102 80 00": 0.625, "3102 90 00": 0.847,
    "3105 30 00": 0.339, "3105 40 00": 0.173, "3105 90 80": 0.248, "7202 11": 1.361,
    "7207 20 15": 1.364, "7207 20 17": 1.364, "7208": 1.37, "7209": 1.458,
    "7210": 1.491, "7211 19 00": 1.37, "7211 23": 1.458, "7211 29 00": 1.458,
    "7212": 1.491, "7213": 1.364, "7214 20 00": 1.364, "7214 99": 1.364,
    "7215": 1.364, "7216": 1.364, "7217 10": 1.364, "7217 90": 1.397,
    "7226 91": 1.577, "7301": 1.458, "7307 29": 1.173, "7307 99": 1.383,
    "7308": 1.491, "7309": 1.491, "7326 20 00": 1.397, "7326 90 98": 1.491,
    "7601": 1.423, "7604 10 10": 1.485, "7604 10 90": 1.493, "7604 21 00": 1.493,
    "7604 29 10": 1.485, "7604 29 90": 1.493, "7605": 1.485, "7606": 1.485,
    "7607": 1.599, "7608": 1.493, "7610 90": 1.493, "7610 90 90": 1.493,
    "7612": 1.594, "7614": 1.485, "7616 99 90": 1.485,
}
# Second Column B figure where the Annex gives one (indicator (2), years 2028 to 2030); also carried forward from 2031.
BENCHMARK_B_2028 = {
    "7202 11": 1.277, "7226 91": 1.409, "7307 29": 1.135,
}

# The Annex row or rows each benchmark is read from, and the route used (lines from the site's calculator keep their own source).
BENCHMARK_ROW = {
    "2523 10 00 10": "2523 10 00 10, white clinker (site calculator source: Commission Excel transcription of 2025/2620, 6 Feb 2026)",
    "2523 10 00 90": "2523 10 00 90, grey clinker (site calculator source: Commission Excel transcription of 2025/2620, 6 Feb 2026)",
    "2814 20 00": "2814 20 00, ammonia in aqueous solution (site calculator source: Commission Excel transcription of 2025/2620, 6 Feb 2026)",
    "7604 10 10": "7604 10 10, route (K) (site calculator source: Commission Excel transcription of 2025/2620, 6 Feb 2026)",
    "2523 21 00": "2523 21 00",
    "2523 29 00": "2523 29 00",
    "2814 10 00": "2814 10 00",
    "3102 10 12": "3102 10 12",
    "3102 10 15": "3102 10 15",
    "3102 10 19": "3102 10 19",
    "3102 10 90": "3102 10 90",
    "3102 21 00": "3102 21 00",
    "3102 30 90": "3102 30 90",
    "3102 40 10": "3102 40 10",
    "3102 60 00": "3102 60 00",
    "3102 80 00": "3102 80 00",
    "3102 90 00": "3102 90 00",
    "3105 30 00": "3105 30 00",
    "3105 40 00": "3105 40 00",
    "3105 90 80": "3105 90 80",
    "7202 11": "7202 11 20 to 7202 11 80",
    "7207 20 15": "7207 20 15, route (C)",
    "7207 20 17": "7207 20 17, route (C)",
    "7208": "7208 10 00 to 7208 90 80, route (C)",
    "7209": "7209 15 00 to 7209 90 80, route (C)",
    "7210": "7210 11 00 to 7210 90 80, route (C)",
    "7211 19 00": "7211 19 00, route (C)",
    "7211 23": "7211 23 20 to 7211 23 80, route (C)",
    "7211 29 00": "7211 29 00, route (C)",
    "7212": "7212 10 10 to 7212 60 00, route (C)",
    "7213": "7213 10 00 to 7213 99 90, route (C)",
    "7214 20 00": "7214 20 00, route (C)",
    "7214 99": "7214 99 10 to 7214 99 95, route (C)",
    "7215": "7215 10 00 to 7215 90 00, route (C)",
    "7216": "7216 10 00 to 7216 99 00, route (C)",
    "7217 10": "7217 10 10 to 7217 10 90, route (C)",
    "7217 90": "7217 90 20 to 7217 90 90, route (C)",
    "7226 91": "7226 91 20 to 7226 91 99, route (F)",
    "7301": "7301 10 00 to 7301 20 00, route (C)",
    "7307 29": "7307 29 10 to 7307 29 80",
    "7307 99": "7307 99 10 to 7307 99 80, route (C)",
    "7308": "7308 10 00 to 7308 90 98, route (C)",
    "7309": "7309 00 10 to 7309 00 90, route (C)",
    "7326 20 00": "7326 20 00, route (C)",
    "7326 90 98": "7326 90 98, route (C)",
    "7601": "7601 10 10 to 7601 20 80, route (K)",
    "7604 10 90": "7604 10 90, route (K)",
    "7604 21 00": "7604 21 00, route (K)",
    "7604 29 10": "7604 29 10, route (K)",
    "7604 29 90": "7604 29 90, route (K)",
    "7605": "7605 11 00 to 7605 29 00, route (K)",
    "7606": "7606 11 30 to 7606 92 00, route (K)",
    "7607": "7607 11 11 to 7607 20 99, route (K)",
    "7608": "7608 10 00 to 7608 20 89, route (K)",
    "7610 90": "7610 90 10 to 7610 90 90, route (K)",
    "7610 90 90": "7610 90 90, route (K)",
    "7612": "7612 10 00 to 7612 90 80, route (K)",
    "7614": "7614 10 00 to 7614 90 00, route (K)",
    "7616 99 90": "7616 99 90, route (K)",
}

FERTILISERS = "Fertilisers"
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "cbam-cn-codes-egypt-2026.json")


def markup(sector, year):
    """Mark-up on the default value for a CBAM sector and import year."""
    if sector == FERTILISERS:
        return 0.01
    return 0.10 if year == 2026 else 0.20 if year == 2027 else 0.30


def certificates(tonnes, default, benchmark_b, year, sector):
    """CBAM certificates to surrender on the default value. Never below zero."""
    if year not in CBAM_FACTOR:
        raise ValueError("year must be 2026 to 2034")
    if tonnes < 0 or default < 0 or benchmark_b < 0:
        raise ValueError("inputs must be 0 or more")
    per_t = default * (1 + markup(sector, year)) - benchmark_b * CBAM_FACTOR[year]
    return max(0.0, tonnes * per_t)


def benchmark_for(b_2026, b_2028, year):
    """The benchmark for an import year: 2026-27 value, 2028-30 value where one exists, and from 2031 the latest
    published one (latest published benchmark; the EU has not yet set values for 2031 onward)."""
    return b_2028 if (b_2028 is not None and year >= 2028) else b_2026


def path(tonnes, default, benchmark_b, sector, b_2028=None):
    """Certificates for each year 2026 to 2034."""
    return {y: certificates(tonnes, default, benchmark_for(benchmark_b, b_2028, y), y, sector)
            for y in CBAM_FACTOR}


def load(path_=DATA):
    """The dataset rows, keyed by CN code as printed (for example '3102 10 19')."""
    with open(path_, encoding="utf-8") as fh:
        return {c["cn_code"]: c for c in json.load(fh)["codes"]}


def for_code(cn_code, tonnes, year, rows=None):
    """Certificates for a CN line in the dataset that has a Column B benchmark here."""
    rows = rows or load()
    c = rows[cn_code]
    b = BENCHMARK_B[cn_code]
    b = benchmark_for(b, BENCHMARK_B_2028.get(cn_code), year)
    return certificates(tonnes, c["default_values"]["total_tco2e_per_t"], b, year, c["sector"])


# --- Added 29 Nov 2026: the whole Column B table, so every line and every CN8 good gets its benchmark ----------------
# Source: Implementing Regulation (EU) 2025/2620, Annex, point 5.3, as printed in the Official Journal of 22.12.2025
# (data/cbam-benchmarks-ir-2025-2620.csv, checked row by row against the Commission's own workbook). Selection follows
# Annex point 5.1 and the route notes at the head of Annex I to Implementing Regulation (EU) 2025/2621 as replaced by
# Implementing Regulation (EU) 2026/1740.
import re as _re

BENCHMARK_TABLE = os.path.join(os.path.dirname(DATA), "cbam-benchmarks-ir-2025-2620.csv")
# Cross-sectoral correction factor: 100% for each year 2026 to 2030 (Implementing Decision (EU) 2026/1862, Article 1).
CSCF = {2026: 1.0, 2027: 1.0, 2028: 1.0, 2029: 1.0, 2030: 1.0}


def basis(year):
    """How firm the benchmark side of the formula is for an import year.

    2026: the benchmarks of 2025/2620 apply. 2027 to 2030: the same table is in force, but recital 10 of 2025/2620
    foresees updated benchmarks for goods imported from 1 January 2027, and none had been published on 29 Nov 2026.
    2031 to 2034: no benchmark and no correction factor is set, so the latest figures are carried forward."""
    if year not in CBAM_FACTOR:
        raise ValueError("year must be 2026 to 2034")
    if year == 2026:
        return "in force"
    return "in force, update foreseen" if year <= 2030 else "carried forward"


def _parse_cell(raw):
    """'1.613 (F)(1); 0.788 (G)(1)' -> [(1.613, {'F'}, {1}), (0.788, {'G'}, {1})]"""
    out = []
    for part in [x.strip() for x in (raw or "").split(";") if x.strip()]:
        m = _re.match(r"^([0-9]+(?:\.[0-9]+)?)\s*((?:\([A-Z0-9]\))*)$", part)
        if not m:
            raise ValueError("cannot read benchmark cell: %r" % part)
        tags = _re.findall(r"\(([A-Z0-9])\)", m.group(2))
        out.append((float(m.group(1)), {t for t in tags if t.isalpha()}, {int(t) for t in tags if t.isdigit()}))
    return out


def load_benchmarks(path=BENCHMARK_TABLE):
    """The Column B table keyed by the eight CN digits."""
    with open(path, encoding="utf-8", newline="") as fh:
        return {_re.sub(r"\D", "", r["cn8"]): {"cn8": r["cn8"], "description": r["description"],
                                              "a": _parse_cell(r["column_a_bmg_star"]), "b": _parse_cell(r["column_b_bmg"])}
                for r in csv.DictReader(fh)}


def select_benchmark(values, routes, year):
    """Pick the Column B figure for a default line's route letters and an import year. Returns (figure, rule).

    Period: indicator (1) is for production years 2026-27 and (2) for 2028-30; a figure without one holds for both, and
    the 2028-30 figure is carried forward after 2030. Route: a lone figure without a route letter does not depend on the
    route; otherwise the figure tagged with the default line's route is used, and where several alloy grades match, the
    highest (Annex point 5.1)."""
    period = 1 if year <= 2027 else 2
    v = [x for x in values if not x[2] or period in x[2]]
    if not v:
        return None, "no figure for the period"
    if len(v) == 1 and not v[0][1]:
        return v[0][0], "one figure, independent of route"
    tagged = [x for x in v if x[1]]
    if not tagged:
        return max(x[0] for x in v), "several figures without a route: highest"
    hit = [x for x in tagged if x[1] & set(routes)]
    if not hit:
        return None, "no figure for route " + "/".join(sorted(routes)) if routes else "route-specific row, no route on the default line"
    letters = sorted(set().union(*[x[1] & set(routes) for x in hit]))
    return max(x[0] for x in hit), "route " + "/".join(letters) + (" (highest of several grades)" if len(hit) > 1 else "")


def routes_of(route_code):
    """'(C)/(F)' -> {'C', 'F'}"""
    return set(_re.findall(r"\(([A-Z])\)", route_code or ""))


def benchmark_b(cn8, route_code, year, table=None):
    """Column B benchmark for one CN8 good, the default line's route indicator and an import year: (figure, rule)."""
    table = table or load_benchmarks()
    row = table.get(_re.sub(r"\D", "", cn8)[:8])
    if row is None:
        return None, "no benchmark row"
    return select_benchmark(row["b"], routes_of(route_code), year)


def line_for(cn8, rows=None):
    """The default line that covers a CN8 good: the longest line code (eight digits or fewer) that the good's code starts with."""
    rows = rows or load()
    digits = _re.sub(r"\D", "", cn8)[:8]
    best = None
    for c in rows.values():
        d = c["code_digits"]
        if len(d) <= 8 and digits.startswith(d) and (best is None or len(d) > len(best["code_digits"])):
            best = c
    return best


def for_cn8(cn8, tonnes, year, rows=None, table=None):
    """Certificates on the default value for any CN8 good covered by the tables (not only the 59 lines of BENCHMARK_B)."""
    line = line_for(cn8, rows)
    if line is None:
        raise KeyError("no default line covers %s" % cn8)
    b, rule = benchmark_b(cn8, (line.get("production_route") or {}).get("code"), year, table)
    if b is None:
        raise ValueError("no Column B benchmark for %s: %s" % (cn8, rule))
    return certificates(tonnes, line["default_values"]["total_tco2e_per_t"], b, year, line["sector"])
