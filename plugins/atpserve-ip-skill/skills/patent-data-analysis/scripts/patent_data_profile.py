#!/usr/bin/env python3
"""Profile a patent list (Excel or CSV) and print landscape statistics as JSON.

Works offline on the student's own file. Requires pandas (and openpyxl for
.xlsx files).

Usage:
    python3 patent_data_profile.py FILE [--sheet NAME] [--map JSON] [--top N]
"""
import argparse
import json
import re
import sys
from collections import Counter

try:
    import pandas as pd
except ImportError:  # pragma: no cover
    sys.exit("pandas is required: pip install pandas openpyxl")

# Standard field -> name patterns, checked in order. Earlier fields win a column.
PATTERNS = [
    ("publication_number", ["publicationnumber", "publicationno", "pubno", "patentnumber", "patentno",
                            "documentnumber", "documentno", "displaykey", "patentid",
                            "เลขที่ประกาศ", "เลขที่สิทธิบัตร", "เลขที่เอกสาร", "เลขประกาศ"]),
    ("application_number", ["applicationnumber", "applicationno", "applno", "filingnumber", "เลขที่คำขอ", "เลขคำขอ"]),
    ("family_id", ["familyid", "inpadocfamily", "simplefamily", "family", "เลขที่ตระกูล"]),
    ("cited_by_count", ["citedbycount", "citedby", "forwardcitation", "timescited", "citingcount", "จำนวนการอ้างอิง"]),
    ("priority_date", ["prioritydate", "earliestpriority", "priority", "วันที่ถือสิทธิ", "วันบุริมสิทธิ"]),
    ("application_date", ["applicationdate", "filingdate", "datefiled", "filed", "appdate",
                          "วันยื่นคำขอ", "วันที่ยื่น", "วันขอ", "วันยื่น"]),
    ("publication_date", ["publicationdate", "pubdate", "published", "วันประกาศโฆษณา", "วันที่ประกาศ", "วันประกาศ"]),
    ("grant_date", ["grantdate", "issuedate", "dateofgrant", "วันออกสิทธิบัตร", "วันรับจดทะเบียน", "วันที่จดทะเบียน"]),
    ("legal_status", ["simplelegalstatus", "legalstatus", "status", "สถานะ"]),
    ("assignee", ["currentassignee", "assignee", "applicant", "owner", "proprietor", "patentee",
                  "ผู้ขอ", "ผู้ทรงสิทธิ", "เจ้าของ"]),
    ("inventor", ["inventor", "ผู้ประดิษฐ์", "ผู้ออกแบบ"]),
    ("cpc", ["cpc", "cooperativeclass"]),
    ("ipc", ["ipc", "internationalclass", "intcl", "สัญลักษณ์จำแนก"]),
    ("country", ["country", "authority", "jurisdiction", "office", "ประเทศ", "สำนักงาน"]),
    ("patent_type", ["patenttype", "type", "kind", "ประเภท"]),
    ("claims", ["claims", "claim", "ข้อถือสิทธิ"]),
    ("abstract", ["abstract", "summary", "บทคัดย่อ", "บทสรุป"]),
    ("title", ["title", "ชื่อการประดิษฐ์", "ชื่อเรื่อง", "ชื่อที่แสดง"]),
]
DATE_FIELDS = ["application_date", "priority_date", "publication_date", "grant_date"]
SPLIT_RE = re.compile(r"\s*(?:;|\||\n|\r)+\s*")


def norm(name):
    return re.sub(r"[\s_\-./():#]+", "", str(name)).lower()


def read_table(path, sheet=None):
    lower = path.lower()
    if lower.endswith((".csv", ".tsv", ".txt")):
        sep = "\t" if lower.endswith(".tsv") else None
        for enc in ("utf-8-sig", "utf-8", "cp874", "latin-1"):
            try:
                raw = pd.read_csv(path, header=None, sep=sep, engine="python", dtype=str, encoding=enc)
                return raw, "(csv)", ["(csv)"]
            except UnicodeDecodeError:
                continue
        sys.exit("Could not decode the CSV file")
    book = pd.read_excel(path, sheet_name=None, header=None, dtype=str)
    names = list(book.keys())
    if sheet:
        if sheet not in book:
            sys.exit(f"Sheet not found: {sheet}. Available: {names}")
        return book[sheet], sheet, names
    best = max(names, key=lambda n: len(book[n].dropna(how="all")))
    return book[best], best, names


def find_header(raw):
    """Pick the first of the top 30 rows that best matches known column names."""
    best_row, best_score = 0, -1
    for i in range(min(30, len(raw))):
        cells = [c for c in raw.iloc[i].tolist() if isinstance(c, str) and c.strip()]
        if len(cells) < 2:
            continue
        hits = sum(1 for c in cells if any(p in norm(c) for _, pats in PATTERNS for p in pats))
        score = hits * 10 + len(cells)
        if score > best_score:
            best_row, best_score = i, score
    return best_row


def map_columns(columns, overrides):
    mapping, used = {}, set()
    for field, col in overrides.items():
        if col not in columns:
            sys.exit(f"--map column not found: {col!r}. Columns: {list(columns)}")
        mapping[field] = col
        used.add(col)
    for field, pats in PATTERNS:
        if field in mapping:
            continue
        for pat in pats:
            match = next((c for c in columns if c not in used and pat in norm(c)), None)
            if match is not None:
                mapping[field] = match
                used.add(match)
                break
    return mapping


def parse_year(value):
    if value is None:
        return None
    s = str(value).strip()
    if not s or s.lower() in ("nan", "nat", "none", "-"):
        return None
    m = re.fullmatch(r"(1[89]\d\d|2[0-5]\d\d)[01]\d[0-3]\d", s)  # yyyymmdd
    if not m:
        m = re.search(r"(?<!\d)(1[89]\d\d|2[0-5]\d\d)(?!\d)", s)
    if m:
        y = int(m.group(1))
    else:
        if re.fullmatch(r"\d{5}(\.\d+)?", s):  # Excel serial date
            try:
                y = (pd.Timestamp("1899-12-30") + pd.Timedelta(days=float(s))).year
            except Exception:
                return None
        else:
            return None
    if y > 2400:  # Buddhist Era
        y -= 543
    return y if 1850 <= y <= 2100 else None


def split_values(value):
    if value is None:
        return []
    s = str(value).strip()
    if not s or s.lower() in ("nan", "none", "-"):
        return []
    return [p.strip() for p in SPLIT_RE.split(s) if p.strip()]


def top(counter, n):
    return [{"name": k, "count": v} for k, v in counter.most_common(n)]


ACADEMIC_RE = re.compile(r"UNIV|INSTITUT|COLLEGE|ACADEM|RESEARCH|\bLAB\b|LABORATOR|SCHOOL|มหาวิทยาลัย|สถาบัน|วิทยาลัย|ศูนย์วิจัย|สำนักงานพัฒนา")
COMPANY_RE = re.compile(r"\bCO\b|\bLTD\b|LIMITED|\bINC\b|CORP|\bLLC\b|GMBH|\bAG\b|\bSA\b|\bPLC\b|COMPANY|บริษัท|จำกัด|ห้างหุ้นส่วน|\bKK\b|\bPTE\b")
DEAD_RE = re.compile(r"laps|expir|withdraw|abandon|reject|refus|revok|ceased|dead|inactive|สิ้น|ละทิ้ง|หมดอายุ|ถอน|ยกคำขอ|เพิกถอน", re.I)


def applicant_type(name):
    if ACADEMIC_RE.search(name):
        return "academic_or_research"
    if COMPANY_RE.search(name):
        return "company"
    return "other_or_individual"


def build_insights(df, mapping, years, assignee_lists, n):
    """Derived metrics that support interpretation. Every value is computed from the file."""
    import datetime
    ins = {}
    this_year = datetime.date.today().year

    def values(field, i):
        return split_values(df.at[i, mapping[field]]) if field in mapping else []

    idx = list(df.index)
    yr = {i: (int(years[i]) if years is not None and years[i] == years[i] and years[i] is not None else None) for i in idx}
    known = sorted(y for y in yr.values() if y is not None)

    # Trend
    if known:
        complete = [y for y in known if y <= this_year - 2]
        counts = Counter(known)
        trend = {"incomplete_years_assumed": [y for y in sorted(counts) if y > this_year - 2],
                 "peak_year": max(counts, key=lambda y: counts[y]), "peak_count": max(counts.values())}
        if complete:
            last = max(complete)
            recent = [last - 2, last - 1, last]
            prior = [last - 5, last - 4, last - 3]
            r, p = sum(counts[y] for y in recent), sum(counts[y] for y in prior)
            trend["recent_3_complete_years"] = {"years": recent, "records": r}
            trend["previous_3_years"] = {"years": prior, "records": p}
            trend["change_pct_recent_vs_previous"] = round(100 * (r - p) / p, 1) if p else None
            trend["recent_share_of_all_pct"] = round(100 * r / n, 1)
        ins["trend"] = trend

    # Applicants
    if assignee_lists is not None:
        ac = Counter(a for lst in assignee_lists for a in set(lst))
        types = Counter()
        for a, c in ac.items():
            types[applicant_type(a)] += c
        total = sum(types.values()) or 1
        ins["applicant_types_pct"] = {k: round(100 * v / total, 1) for k, v in types.most_common()}
        ins["applicant_type_note"] = "Types are guessed from words in the name; check them before quoting."

        first = {}
        for lst, i in zip(assignee_lists, idx):
            for a in lst:
                if yr[i] is not None:
                    first[a] = min(first.get(a, 9999), yr[i])
        if known:
            cut = max(known) - 3
            newcomers = sorted(((a, ac[a], y) for a, y in first.items() if y >= cut), key=lambda t: -t[1])
            ins["new_entrants_last_4_years"] = [{"name": a, "records": c, "first_year": y} for a, c, y in newcomers[:8]]

        all_countries = set()
        if "country" in mapping:
            for i in idx:
                all_countries.update(c.upper() for c in values("country", i))
        profiles = []
        for name, cnt in ac.most_common(8):
            rows = [i for lst, i in zip(assignee_lists, idx) if name in lst]
            ys = [yr[i] for i in rows if yr[i] is not None]
            prof = {"name": name, "records": cnt, "type": applicant_type(name)}
            if ys:
                prof["first_year"], prof["last_year"] = min(ys), max(ys)
                last3 = [y for y in ys if y >= max(known) - 2]
                prof["share_filed_in_last_3_years_pct"] = round(100 * len(last3) / len(ys), 1)
            if "country" in mapping:
                cc = Counter(c.upper() for i in rows for c in set(values("country", i)))
                prof["countries"] = dict(cc.most_common())
                prof["home_country_share_pct"] = round(100 * cc.most_common(1)[0][1] / len(rows), 1) if cc else None
                prof["countries_not_filed_in"] = sorted(all_countries - set(cc))
            for field, key in (("ipc", "top_ipc_subclasses"), ("cpc", "top_cpc_subclasses")):
                if field in mapping:
                    sub = Counter()
                    for i in rows:
                        codes = {re.sub(r"\s+", "", c).upper()[:4] for c in re.split(r"[;|,\n\r]+", str(df.at[i, mapping[field]]))}
                        sub.update(c for c in codes if re.match(r"^[A-HY]\d{2}[A-Z]", c))
                    prof[key] = dict(sub.most_common(4))
            if "legal_status" in mapping:
                prof["status"] = dict(Counter(s for i in rows for s in values("legal_status", i)).most_common())
            profiles.append(prof)
        ins["top_applicant_profiles"] = profiles

        pairs = Counter()
        for lst in assignee_lists:
            u = sorted(set(lst))
            for a in range(len(u)):
                for b in range(a + 1, len(u)):
                    pairs[(u[a], u[b])] += 1
        ins["co_applications"] = {"records_with_several_applicants": int(sum(1 for lst in assignee_lists if len(set(lst)) > 1)),
                                  "top_pairs": [{"pair": list(k), "records": v} for k, v in pairs.most_common(5)]}

    # Technology momentum
    for field in ("ipc", "cpc"):
        if field in mapping and known:
            last = max(y for y in known if y <= this_year - 2) if any(y <= this_year - 2 for y in known) else max(known)
            recent_rows = [i for i in idx if yr[i] is not None and last - 2 <= yr[i] <= last]
            early_rows = [i for i in idx if yr[i] is not None and yr[i] < last - 2]

            def subs(rows):
                c = Counter()
                for i in rows:
                    codes = {re.sub(r"\s+", "", x).upper()[:4] for x in re.split(r"[;|,\n\r]+", str(df.at[i, mapping[field]]))}
                    c.update(x for x in codes if re.match(r"^[A-HY]\d{2}[A-Z]", x))
                return c
            rc, ec = subs(recent_rows), subs(early_rows)
            mom = []
            for code in set(rc) | set(ec):
                if rc[code] + ec[code] < 5:
                    continue
                rs = 100 * rc[code] / len(recent_rows) if recent_rows else 0
                es = 100 * ec[code] / len(early_rows) if early_rows else 0
                mom.append({"code": code, "recent_share_pct": round(rs, 1), "earlier_share_pct": round(es, 1),
                            "shift_points": round(rs - es, 1), "records": rc[code] + ec[code]})
            mom.sort(key=lambda m: -m["shift_points"])
            ins[f"{field}_momentum"] = {"recent_years": [last - 2, last], "rising": [m for m in mom if m["shift_points"] > 0][:4],
                                         "fading": [m for m in mom[::-1] if m["shift_points"] < 0][:4]}

    # Records no longer in force (as written in the file)
    if "legal_status" in mapping:
        dead = [i for i in idx if DEAD_RE.search(str(df.at[i, mapping["legal_status"]]))]
        ins["not_in_force_as_written"] = {"records": len(dead), "share_pct": round(100 * len(dead) / n, 1) if n else 0,
                                          "note": "Matched on status wording; verify each at the patent office before relying on it."}
        if "country" in mapping:
            sc = {}
            for i in idx:
                for c in set(values("country", i)):
                    for st in values("legal_status", i):
                        sc.setdefault(c.upper(), Counter())[st] += 1
            ins["status_by_country"] = {c: dict(v.most_common()) for c, v in sorted(sc.items(), key=lambda kv: -sum(kv[1].values()))[:8]}
    return ins



def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--sheet")
    ap.add_argument("--map", default="{}", help='JSON, e.g. {"assignee": "Owner name"}')
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()

    try:
        overrides = json.loads(args.map)
    except json.JSONDecodeError as exc:
        sys.exit(f"--map is not valid JSON: {exc}")

    raw, sheet, sheets = read_table(args.file, args.sheet)
    raw = raw.reset_index(drop=True)
    if raw.dropna(how="all").empty:
        sys.exit("The sheet is empty")
    h = find_header(raw)
    columns = [str(c).strip() if isinstance(c, str) and c.strip() else f"column_{i + 1}"
               for i, c in enumerate(raw.iloc[h].tolist())]
    df = raw.iloc[h + 1:].copy()
    df.columns = columns
    df = df.dropna(how="all")  # keep the original index so row numbers match the sheet
    n = len(df)

    mapping = map_columns(columns, overrides)
    unmapped = [c for c in columns if c not in mapping.values()]

    def col(field):
        return df[mapping[field]] if field in mapping else None

    fill = {}
    for field, c in mapping.items():
        s = df[c].astype(str).str.strip()
        filled = int((df[c].notna() & ~s.str.lower().isin(["", "nan", "none", "-"])).sum())
        fill[field] = {"column": c, "filled_pct": round(100 * filled / n, 1) if n else 0.0}

    out = {
        "file": args.file,
        "sheet": sheet,
        "sheets_available": sheets,
        "header_row": h + 1,
        "records": n,
        "mapping": fill,
        "unmapped_columns": unmapped,
        "notes": [],
    }

    # Duplicates
    if col("publication_number") is not None:
        pn = col("publication_number").dropna().astype(str).str.strip().str.upper()
        pn = pn[pn != ""]
        out["duplicate_publication_numbers"] = int(pn.duplicated().sum())
    if col("family_id") is not None:
        fam = col("family_id").dropna().astype(str).str.strip()
        out["distinct_families"] = int(fam[fam != ""].nunique())

    # Year basis
    year_basis = next((f for f in ["application_date", "priority_date", "publication_date", "grant_date"]
                       if f in mapping), None)
    years = None
    if year_basis:
        years = col(year_basis).map(parse_year)
        counts = Counter(int(y) for y in years.dropna())
        out["year_basis"] = year_basis
        out["by_year"] = [{"year": y, "count": counts[y]} for y in sorted(counts)]
        out["year_unparsed"] = int(years.isna().sum())
        if counts:
            out["year_range"] = [min(counts), max(counts)]
            out["notes"].append("The most recent 1-2 years are usually incomplete because of publication lag.")
    else:
        out["notes"].append("No date column was mapped, so no trend could be computed.")

    # Assignees
    assignee_lists = None
    if col("assignee") is not None:
        assignee_lists = col("assignee").map(lambda v: [re.sub(r"\s+", " ", a).upper() for a in split_values(v)])
        ac = Counter(a for lst in assignee_lists for a in set(lst))
        out["distinct_assignees"] = len(ac)
        out["top_assignees"] = top(ac, args.top)
        if n:
            ranked = [k for k, _ in ac.most_common()]

            def share(k):
                leaders_k = set(ranked[:k])
                return round(100 * sum(1 for lst in assignee_lists if leaders_k.intersection(lst)) / n, 1)

            out["assignee_concentration_pct"] = {"top1": share(1), "top5": share(5), "top10": share(10)}
            out["notes"].append("Assignee names are only trimmed and uppercased; variants of one company are not merged.")
        if years is not None:
            leaders = [k for k, _ in ac.most_common(5)]
            matrix = {}
            for name in leaders:
                yc = Counter(int(y) for lst, y in zip(assignee_lists, years) if y == y and y is not None and name in lst)
                matrix[name] = {str(y): yc[y] for y in sorted(yc)}
            out["top5_assignees_by_year"] = matrix

    # Inventors
    if col("inventor") is not None:
        ic = Counter(i.upper() for v in col("inventor") for i in set(split_values(v)))
        out["top_inventors"] = top(ic, args.top)

    # Geography
    if col("country") is not None:
        cc = Counter(c.upper() for v in col("country") for c in set(split_values(v)))
        out["by_country"] = top(cc, args.top)
        out["country_basis"] = "country column"
    elif col("publication_number") is not None:
        pref = col("publication_number").dropna().astype(str).str.strip().str.upper().str.extract(r"^([A-Z]{2})")[0]
        cc = Counter(pref.dropna())
        if cc:
            out["by_country"] = top(cc, args.top)
            out["country_basis"] = "first two letters of publication number"

    # Classification
    for field in ("ipc", "cpc"):
        if col(field) is not None:
            full, sub = Counter(), Counter()
            for v in col(field):
                codes = {re.sub(r"\s+", "", c).upper() for c in re.split(r"[;|,\n\r]+", str(v)) if c and str(v).lower() != "nan"}
                codes = {c for c in codes if re.match(r"^[A-HY]\d{2}[A-Z]", c)}
                full.update(codes)
                sub.update({c[:4] for c in codes})
            out[f"{field}_subclass_top"] = top(sub, args.top)
            out[f"{field}_full_top"] = top(full, args.top)

    # Legal status and type
    for field, key in (("legal_status", "by_legal_status"), ("patent_type", "by_patent_type")):
        if col(field) is not None:
            sc = Counter(s for v in col(field) for s in split_values(v))
            out[key] = top(sc, args.top)

    # Most cited
    if col("cited_by_count") is not None:
        cited = pd.to_numeric(col("cited_by_count"), errors="coerce")
        idx = cited.dropna().sort_values(ascending=False).head(5).index
        rows = []
        for i in idx:
            rows.append({
                "row": int(i) + 1,
                "publication_number": str(df.at[i, mapping["publication_number"]]) if "publication_number" in mapping else None,
                "title": str(df.at[i, mapping["title"]])[:120] if "title" in mapping else None,
                "cited_by_count": float(cited.at[i]),
            })
        out["most_cited"] = rows

    out["insights"] = build_insights(df, mapping, years, assignee_lists, n)

    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
