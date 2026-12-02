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

    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
