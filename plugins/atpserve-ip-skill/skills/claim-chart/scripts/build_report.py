#!/usr/bin/env python3
"""Build a visual IP report (one self-contained HTML file) from a JSON spec.

No external libraries, fonts, scripts, or network access are used. The output
opens in any browser and prints cleanly to PDF.

Usage:
    python3 build_report.py SPEC.json -o report.html
    python3 build_report.py SPEC.json --profile profile.json -o report.html
    python3 build_report.py SPEC.json --infographic -o infographic.html

SPEC.json (all text in the user's language):
{
  "title": "...", "subtitle": "...", "headline": "one-sentence main finding",
  "kpis": [{"value": "150", "label": "records", "note": "2015-2025"}],
  "sections": [
    {"type": "chart", "chart": "column", "title": "...", "note": "...",
     "data": [{"label": "2020", "value": 19}]},
    {"type": "chart", "chart": "bar", "title": "...", "unit": "",
     "data": [{"label": "Applicant A", "value": 39}]},
    {"type": "chart", "chart": "shift", "title": "...", "from_label": "Before",
     "to_label": "Recent", "unit": "%", "data": [{"label": "X", "from": 17, "to": 27}]},
    {"type": "findings", "title": "...", "labels": ["Shows", "Means", "Next"],
     "items": [{"title": "...", "shows": "...", "means": "...", "next": "..."}]},
    {"type": "table", "title": "...", "columns": ["A", "B"],
     "rows": [["text", {"status": "present", "text": "page 3"}]]},
    {"type": "tree", "title": "...", "nodes": [{"id": "1", "label": "Claim 1", "parent": null, "tag": "independent"}]},
    {"type": "text", "title": "...", "body": "paragraph\\nparagraph"},
    {"type": "expert_view", "title": "...", "items": ["...", "...", "..."]}
  ],
  "limits": ["..."], "footer": "optional override"
}

Table cell status values: present, unclear, absent, high, medium, low,
unassessed, info. With --profile, sections of type {"type": "auto_charts"} are
replaced by charts built from the profiler output (patent_data_profile.py).
"""
import argparse
import html
import json
import sys

DEFAULT_FOOTER = ("Prepared with ATP Serve IP Skill (atpserve.com). A preliminary analysis of the "
                  "material supplied by the user. Not legal advice.")

CSS = """
:root{--ink:#191919;--ink2:#666;--line:#e6e6e6;--surface:#fff;--plane:#f6f7f9;--accent:#257de0;
--accent-dark:#1b64be;--accent-light:#84b9f3;--wash:#eef5fd;--good:#0aac23;--warn:#fbb315;--serious:#f18a59;--crit:#dc3c3d}
*{box-sizing:border-box}
body{margin:0;background:var(--plane);color:var(--ink);font:15px/1.6 "Sarabun","Noto Sans Thai","Leelawadee UI","Segoe UI",Tahoma,Arial,sans-serif}
.page{max-width:980px;margin:0 auto;background:var(--surface);padding:44px 52px 28px}
header .brand{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent-dark);font-weight:700}
h1{font-size:28px;line-height:1.25;margin:6px 0 4px}
.sub{color:var(--ink2);margin:0 0 22px}
.headline{border-left:4px solid var(--accent);background:var(--wash);padding:16px 20px;font-size:19px;line-height:1.5;font-weight:600;border-radius:0 6px 6px 0;margin:0 0 26px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:0 0 30px}
.kpi{border:1px solid var(--line);border-radius:8px;padding:14px 16px}
.kpi .v{font-size:28px;font-weight:700;line-height:1.15}
.kpi .l{font-size:13.5px;font-weight:600;margin-top:4px}
.kpi .n{font-size:12.5px;color:var(--ink2);margin-top:2px}
section{margin:0 0 34px;break-inside:avoid}
h2{font-size:18px;margin:0 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.note{color:var(--ink2);font-size:13px;margin:8px 0 0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:28px}
.grid2 section{margin-bottom:26px}
/* column chart */
.cols{display:flex;align-items:flex-end;gap:2px;height:190px;border-bottom:1px solid var(--line);padding-top:22px}
.col{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;position:relative}
.col i{display:block;width:100%;max-width:24px;background:var(--accent);border-radius:4px 4px 0 0;min-height:1px}
.col b{font-size:12px;font-weight:600;position:absolute;line-height:1}
.colx{display:flex;gap:2px;margin-top:4px}.colx span{flex:1;text-align:center;font-size:11.5px;color:var(--ink2)}
/* bar chart */
.bars{display:grid;grid-template-columns:minmax(120px,38%) 1fr auto;gap:9px 10px;align-items:center}
.bars .lab{font-size:13.5px;text-align:right;color:var(--ink);line-height:1.3}
.bars .trk i{display:block;height:16px;background:var(--accent);border-radius:0 4px 4px 0;min-width:2px}
.bars .val{font-size:13px;font-weight:600;min-width:34px}
/* shift chart */
.legend{display:flex;gap:18px;font-size:12.5px;color:var(--ink2);margin:0 0 10px}
.legend span::before{content:"";display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:-1px}
.legend .a::before{background:var(--accent-light)}.legend .b::before{background:var(--accent-dark)}
.shift{display:grid;grid-template-columns:minmax(120px,34%) 1fr 64px;gap:12px 10px;align-items:center}
.shift .lab{font-size:13.5px;text-align:right;line-height:1.3}
.shift .trk{position:relative;height:16px;border-left:1px solid var(--line)}
.shift .trk u{position:absolute;top:7px;height:2px;background:#cfcfcf}
.shift .trk s{position:absolute;top:2px;width:12px;height:12px;border-radius:50%;margin-left:-6px;box-shadow:0 0 0 2px var(--surface)}
.shift .trk s.a{background:var(--accent-light)}.shift .trk s.b{background:var(--accent-dark)}
.shift .d{font-size:13px;font-weight:600}
/* findings */
.finding{border:1px solid var(--line);border-radius:8px;padding:16px 18px;margin:0 0 12px;break-inside:avoid}
.finding h3{margin:0 0 10px;font-size:16px;display:flex;gap:10px;align-items:baseline}
.finding h3 em{font-style:normal;flex:none;width:24px;height:24px;border-radius:50%;background:var(--accent);color:#fff;font-size:13px;display:inline-flex;align-items:center;justify-content:center}
.finding dl{display:grid;grid-template-columns:120px 1fr;gap:6px 14px;margin:0}
.finding dt{font-size:12.5px;font-weight:700;color:var(--ink2)}.finding dd{margin:0}
/* table */
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{text-align:left;font-size:12.5px;color:var(--ink2);border-bottom:1px solid var(--ink2);padding:6px 8px;vertical-align:bottom}
td{border-bottom:1px solid var(--line);padding:8px;vertical-align:top}
.chip{display:inline-block;border-radius:10px;padding:1px 9px;font-size:12px;font-weight:700;white-space:nowrap;border:1px solid}
.chip.present,.chip.low{color:#066d16;border-color:#9bd9a5;background:#eefaf0}
.chip.unclear,.chip.medium{color:#7a5200;border-color:#f3d48a;background:#fff8e6}
.chip.absent,.chip.high{color:#a01f20;border-color:#f0a9a9;background:#fdeeee}
.chip.unassessed,.chip.info{color:var(--ink2);border-color:var(--line);background:var(--plane)}
/* tree */
.tree,.tree ul{list-style:none;margin:0;padding-left:22px}.tree{padding-left:0}
.tree li{position:relative;padding:5px 0 5px 16px;border-left:1px solid var(--line)}
.tree li::before{content:"";position:absolute;left:0;top:17px;width:12px;border-top:1px solid var(--line)}
.tree>li{border-left:none;padding-left:0}.tree>li::before{display:none}
.tree .tag{font-size:11.5px;color:var(--ink2);border:1px solid var(--line);border-radius:10px;padding:0 8px;margin-left:8px}
.tree .tag.independent{color:#fff;background:var(--accent);border-color:var(--accent)}
/* expert view */
.expert{background:#10233f;color:#fff;border-radius:10px;padding:22px 26px}
.expert h2{color:#fff;border-color:rgba(255,255,255,.25)}
.expert ol{margin:0;padding-left:20px}.expert li{margin:0 0 8px}
.limits{font-size:13px;color:var(--ink2)}.limits ul{margin:0;padding-left:18px}
footer{border-top:1px solid var(--line);margin-top:26px;padding-top:12px;font-size:12px;color:var(--ink2)}
.poster .page{max-width:820px;padding:40px 44px 24px}.poster .kpis{grid-template-columns:repeat(4,1fr)}.poster .kpi .v{font-size:24px}.poster h1{font-size:30px}.poster .headline{font-size:21px}
@media (max-width:720px){.page{padding:26px 18px}.grid2{grid-template-columns:1fr}.finding dl{grid-template-columns:1fr}}
@media print{body{background:#fff}.page{max-width:none;padding:0}section,.finding{break-inside:avoid}}
"""

STATUS_ICON = {"present": "✓", "low": "✓", "unclear": "!", "medium": "!", "absent": "✕",
               "high": "✕", "unassessed": "?", "info": "i"}


def e(x):
    return html.escape("" if x is None else str(x))


def num(x):
    try:
        f = float(x)
    except (TypeError, ValueError):
        return e(x)
    return f"{int(f):,}" if f == int(f) else f"{f:,.1f}"


def paragraphs(text):
    return "".join(f"<p>{e(p)}</p>" for p in str(text or "").split("\n") if p.strip())


def chart_column(sec):
    data = sec.get("data", [])
    if not data:
        return ""
    mx = max(float(d["value"]) for d in data) or 1
    peak = max(range(len(data)), key=lambda i: float(data[i]["value"]))
    cols = []
    for i, d in enumerate(data):
        h = 100 * float(d["value"]) / mx
        lab = f"<b style='bottom:calc({h:.1f}% + 4px)'>{num(d['value'])}</b>" if i in (peak, len(data) - 1) and len(data) > 1 else ""
        cols.append(f"<div class='col' title='{e(d['label'])}: {num(d['value'])}'>{lab}<i style='height:{h:.1f}%'></i></div>")
    step = 1 if len(data) <= 14 else 2
    xs = "".join(f"<span>{e(d['label']) if i % step == 0 else ''}</span>" for i, d in enumerate(data))
    return f"<div class='cols'>{''.join(cols)}</div><div class='colx'>{xs}</div>"


def chart_bar(sec):
    data = sec.get("data", [])
    if not data:
        return ""
    mx = max(float(d["value"]) for d in data) or 1
    unit = e(sec.get("unit", ""))
    rows = []
    for d in data:
        w = 100 * float(d["value"]) / mx
        rows.append(f"<div class='lab'>{e(d['label'])}</div><div class='trk' title='{e(d['label'])}: {num(d['value'])}{unit}'>"
                    f"<i style='width:{w:.1f}%'></i></div><div class='val'>{num(d['value'])}{unit}</div>")
    return f"<div class='bars'>{''.join(rows)}</div>"


def chart_shift(sec):
    data = sec.get("data", [])
    if not data:
        return ""
    unit = e(sec.get("unit", ""))
    mx = max(max(float(d["from"]), float(d["to"])) for d in data) * 1.08 or 1
    rows = []
    for d in data:
        a, b = float(d["from"]), float(d["to"])
        lo, hi = min(a, b), max(a, b)
        delta = b - a
        tip = f"{e(d['label'])}: {num(a)}{unit} → {num(b)}{unit}"
        rows.append(f"<div class='lab'>{e(d['label'])}</div><div class='trk' title='{tip}'>"
                    f"<u style='left:{100 * lo / mx:.1f}%;width:{100 * (hi - lo) / mx:.1f}%'></u>"
                    f"<s class='a' style='left:{100 * a / mx:.1f}%'></s><s class='b' style='left:{100 * b / mx:.1f}%'></s></div>"
                    f"<div class='d'>{'+' if delta > 0 else ''}{num(round(delta, 1))}</div>")
    legend = (f"<div class='legend'><span class='a'>{e(sec.get('from_label', 'Earlier'))}</span>"
              f"<span class='b'>{e(sec.get('to_label', 'Recent'))}</span></div>")
    return legend + f"<div class='shift'>{''.join(rows)}</div>"


def render_cell(c):
    if isinstance(c, dict):
        st = str(c.get("status", "info")).lower()
        st = st if st in STATUS_ICON else "info"
        label = c.get("label") or st.capitalize()
        text = f" {e(c.get('text'))}" if c.get("text") else ""
        return f"<span class='chip {st}'>{STATUS_ICON[st]} {e(label)}</span>{text}"
    return e(c).replace("\n", "<br>")


def render_tree(nodes):
    kids = {}
    for n in nodes:
        kids.setdefault(n.get("parent"), []).append(n)

    def walk(parent, top=False):
        items = kids.get(parent, [])
        if not items:
            return ""
        out = []
        for n in items:
            tag = f"<span class='tag {e(n.get('tag'))}'>{e(n.get('tag'))}</span>" if n.get("tag") else ""
            out.append(f"<li><strong>{e(n.get('label'))}</strong>{tag}{walk(n.get('id'))}</li>")
        return f"<ul class='{'tree' if top else ''}'>{''.join(out)}</ul>"
    ids = {n.get("id") for n in nodes}
    roots = [n for n in nodes if n.get("parent") not in ids]
    for n in roots:
        n["parent"] = None
    kids = {}
    for n in nodes:
        kids.setdefault(n.get("parent"), []).append(n)
    return walk(None, top=True)


def render_section(sec):
    t = sec.get("type")
    title = f"<h2>{e(sec['title'])}</h2>" if sec.get("title") else ""
    note = f"<p class='note'>{e(sec['note'])}</p>" if sec.get("note") else ""
    if t == "chart":
        body = {"column": chart_column, "bar": chart_bar, "shift": chart_shift}.get(sec.get("chart"), chart_bar)(sec)
        return f"<section>{title}{body}{note}</section>" if body else ""
    if t == "findings":
        labels = sec.get("labels") or ["What the data shows", "What it means", "What to do next"]
        cards = []
        for i, it in enumerate(sec.get("items", []), 1):
            rows = "".join(f"<dt>{e(lab)}</dt><dd>{e(it.get(key))}</dd>" for lab, key in zip(labels, ("shows", "means", "next")) if it.get(key))
            cards.append(f"<div class='finding'><h3><em>{i}</em>{e(it.get('title'))}</h3><dl>{rows}</dl></div>")
        return f"<section>{title}{''.join(cards)}{note}</section>"
    if t == "table":
        head = "".join(f"<th>{e(c)}</th>" for c in sec.get("columns", []))
        rows = "".join("<tr>" + "".join(f"<td>{render_cell(c)}</td>" for c in r) + "</tr>" for r in sec.get("rows", []))
        return f"<section>{title}<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>{note}</section>"
    if t == "tree":
        return f"<section>{title}{render_tree(sec.get('nodes', []))}{note}</section>"
    if t == "expert_view":
        items = "".join(f"<li>{e(i)}</li>" for i in sec.get("items", []))
        return f"<section class='expert'><h2>{e(sec.get('title') or 'Expert view')}</h2><ol>{items}</ol></section>"
    if t == "text":
        return f"<section>{title}{paragraphs(sec.get('body'))}{note}</section>"
    return ""


def auto_charts(profile, labels=None):
    """Default chart sections from patent_data_profile.py output."""
    L = {"year": "Filings per year", "applicants": "Leading applicants (records)", "countries": "Where protection is sought",
         "shift": "Technology mix: share of filings", "status": "Legal status as written in the file",
         "earlier": "Earlier", "recent": "Recent"}
    L.update(labels or {})
    out = []
    if profile.get("by_year"):
        out.append({"type": "chart", "chart": "column", "title": L["year"],
                    "data": [{"label": str(r["year"]), "value": r["count"]} for r in profile["by_year"]]})
    mom = (profile.get("insights") or {}).get("ipc_momentum") or (profile.get("insights") or {}).get("cpc_momentum")
    if mom and (mom.get("rising") or mom.get("fading")):
        rows = sorted(mom.get("rising", []) + mom.get("fading", []), key=lambda r: -r["shift_points"])
        yrs = mom.get("recent_years", ["", ""])
        out.append({"type": "chart", "chart": "shift", "title": L["shift"], "unit": "%",
                    "from_label": L["earlier"], "to_label": f"{L['recent']} ({yrs[0]}-{yrs[1]})",
                    "data": [{"label": r["code"], "from": r["earlier_share_pct"], "to": r["recent_share_pct"]} for r in rows]})
    if profile.get("top_assignees"):
        out.append({"type": "chart", "chart": "bar", "title": L["applicants"],
                    "data": [{"label": r["name"].title() if r["name"].isascii() else r["name"], "value": r["count"]} for r in profile["top_assignees"][:8]]})
    if profile.get("by_country"):
        out.append({"type": "chart", "chart": "bar", "title": L["countries"],
                    "data": [{"label": r["name"], "value": r["count"]} for r in profile["by_country"][:8]]})
    if profile.get("by_legal_status"):
        out.append({"type": "chart", "chart": "bar", "title": L["status"],
                    "data": [{"label": r["name"], "value": r["count"]} for r in profile["by_legal_status"][:8]]})
    return out


def build(spec, profile=None, infographic=False):
    sections = []
    for sec in spec.get("sections", []):
        if sec.get("type") == "auto_charts":
            if profile:
                sections.extend(auto_charts(profile, sec.get("labels")))
        else:
            sections.append(sec)
    if infographic:
        charts = [s for s in sections if s.get("type") == "chart"][:2]
        finds = [dict(s, items=[{k: v for k, v in it.items() if k != "next"} for it in s.get("items", [])[:3]])
                 for s in sections if s.get("type") == "findings"][:1]
        expert = [s for s in sections if s.get("type") == "expert_view"][:1]
        sections = charts + finds + expert

    parts, run = [], []

    def flush():
        if len(run) >= 2:
            parts.append("<div class='grid2'>" + "".join(render_section(s) for s in run) + "</div>")
        else:
            parts.extend(render_section(s) for s in run)
        run.clear()
    for sec in sections:
        if sec.get("type") == "chart":
            run.append(sec)
            if len(run) == 2:
                flush()
        else:
            flush()
            parts.append(render_section(sec))
    flush()

    kpis = "".join(f"<div class='kpi'><div class='v'>{e(k.get('value'))}</div><div class='l'>{e(k.get('label'))}</div>"
                   f"<div class='n'>{e(k.get('note'))}</div></div>" for k in spec.get("kpis", [])[: 4 if infographic else 6])
    limits = ""
    if spec.get("limits") and not infographic:
        limits = (f"<section class='limits'><h2>{e(spec.get('limits_title') or 'Data and limits')}</h2><ul>"
                  + "".join(f"<li>{e(x)}</li>" for x in spec["limits"]) + "</ul></section>")
    headline = f"<div class='headline'>{e(spec['headline'])}</div>" if spec.get("headline") else ""
    return f"""<!DOCTYPE html>
<html lang="{e(spec.get('language', 'th'))}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(spec.get('title', 'IP Insight Brief'))}</title><style>{CSS}</style></head>
<body class="{'poster' if infographic else ''}"><div class="page">
<header><div class="brand">{e(spec.get('brand', 'ATP Serve IP Skill'))} · {e(spec.get('kind', 'IP Insight Brief'))}</div>
<h1>{e(spec.get('title', ''))}</h1><p class="sub">{e(spec.get('subtitle', ''))}</p></header>
{headline}<div class="kpis">{kpis}</div>
{''.join(parts)}{limits}
<footer>{e(spec.get('footer') or DEFAULT_FOOTER)}</footer>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser(description="Build a visual IP report as one HTML file.")
    ap.add_argument("spec")
    ap.add_argument("-o", "--out", default="ip-report.html")
    ap.add_argument("--profile", help="JSON output of patent_data_profile.py, used by auto_charts sections")
    ap.add_argument("--infographic", action="store_true", help="one-page summary: headline, KPIs, two charts, top three findings")
    args = ap.parse_args()
    try:
        spec = json.load(open(args.spec, encoding="utf-8"))
        profile = json.load(open(args.profile, encoding="utf-8")) if args.profile else None
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit(f"Could not read input: {exc}")
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(build(spec, profile, args.infographic))
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
