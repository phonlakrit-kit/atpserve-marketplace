---
name: fto-screening
description: >
  This skill should be used when a user describes a product or process and
  supplies a set of patents, and asks for "FTO", "freedom to operate",
  "ตรวจ FTO เบื้องต้น", "ผลิตภัณฑ์นี้เสี่ยงละเมิดสิทธิบัตรไหม", "วิเคราะห์ความเสี่ยงการละเมิด",
  "does my product risk infringing these patents", "which of these patents
  block us", or "design around". It is a preliminary preliminary screening of the
  supplied patents only; it does not search any database and is not a legal
  opinion.
metadata:
  version: "0.1.0"
---

# Preliminary FTO Screening

Screen a user's product or process against the patents they supply, and
produce a risk register with reasons.

Ground rules (shared by every skill in this set): use only the supplied
material, never invent patent facts or legal status, cite sources precisely,
reply in the user's language.

State clearly at the start and end of the output: this is a preliminary
screening of a supplied set. It is not a freedom-to-operate opinion. A real FTO
needs a professional search of in-force patents in each target country and
review by a registered patent attorney.

## Input

Ask for whatever is missing.

1. **The product or process**: what it is and how it works, in enough technical
   detail to compare with claims.
2. **Target countries**: where it will be made, sold, used, or imported.
3. **The patents**: an Excel/CSV list or documents. Claims are required for any
   firm finding. Legal status and dates are needed for triage.

## Process

1. **Decompose the product** into technical features (P1, P2 ...). Confirm the
   list with the user when the description leaves gaps.
2. **Triage the patents** using only supplied data:
   - **Territory**: is the patent in a target country? A patent elsewhere does
     not block activity in the target country. Family members in the target
     country may exist; if family data is absent, flag "check for family
     members".
   - **Status**: granted and in force, pending, expired, lapsed, or unknown.
     Use the status as written in the data. If it is missing, mark unknown; do
     not estimate from dates alone, though a filing date more than 20 years ago
     may be noted as "likely expired, verify".
   - **Relevance**: does the title, abstract, or claims relate to any product
     feature?
3. **Map claims for the relevant patents.** For each independent claim, compare
   every element with the product features: ✅ present, ⚠️ unclear, ❌ absent.
   If only an abstract is available, stop at "claims needed" and do not rate
   beyond "unassessed".
4. **Rate the risk** for each patent:

   | Rating | Meaning |
   |---|---|
   | High | In force (or pending with similar claims) in a target country, and all elements of an independent claim appear present |
   | Medium | Most elements present with one or more unclear, or status or territory unconfirmed |
   | Low | At least one element clearly absent, or the patent is outside the target countries, expired, or lapsed |
   | Unassessed | Claims or key data not supplied |

5. **Explore design-arounds** for high and medium items: name the claim element
   that could be removed or changed, and the trade-off for the product. Present
   them as ideas for discussion.
6. **List other options** in general terms: licensing, challenging validity,
   waiting for expiry, or seeking a professional opinion.

## Output

- **Scope statement**: product, target countries, number of patents screened,
  and the disclaimer above.
- **Product feature list**.
- **Risk register**:

  | Patent | Applicant | Country | Status (as supplied) | Closest claim | Rating | Key reason |
  |---|---|---|---|---|---|---|

- **Element mapping** for each high and medium item.
- **Design-around ideas**.
- **Data gaps**: missing claims, statuses, family members, countries.
- **Next steps**: what a professional FTO would add.

## Expert lens

- **Application or granted patent**: a pending application has no enforceable
  claims yet and its scope may change; a granted patent does. Treat them
  differently in the register.
- **Territory first**: check whether each patent, or a family member, exists
  in the target country before spending effort on claims.
- **In force or not**: a granted patent lapses if renewal fees are not paid.
  Status in a spreadsheet goes stale; mark it "verify at the patent office".
- **Expired is not the same as free**: later improvement patents may still
  cover the current version of the technology.
- **Owning a patent does not give freedom to operate**: say so if the user
  appears to assume it.
- **Rank by consequence**: put the one or two patents that could actually stop
  the product at the top, and say what would change the rating.

## Explaining the result

- Explain that FTO concerns other people's patents, while patentability
  concerns the user's own invention. Having a patent does not give freedom
  to operate.
- Explain territoriality and that only in-force claims matter.
- Explain that pending applications can change scope before grant.
- Never state "this product infringes" or "this product is clear". Describe
  how the elements map on the supplied evidence.

## Closing every output

End with:

- **Expert view** (always last, three short bullets):
  1. the single most important point for a decision;
  2. the easiest way to misread this result;
  3. the next step an IP consultant would take, and what it would need.

## Visual deliverable (always)

The result is delivered as visuals first, prose second. Produce all three:

1. **Charts or diagrams in the chat** when a charting or diagram tool is
   available, so the user sees the picture immediately.
2. **A visual report**: one self-contained HTML file built with the bundled
   script. It opens in any browser, works offline, and prints to PDF.
3. **A one-page infographic** of the same content for sharing.

Write a JSON spec, then run:

```bash
python3 "<this skill's directory>/scripts/build_report.py" spec.json -o ip-report.html
python3 "<this skill's directory>/scripts/build_report.py" spec.json --infographic -o ip-infographic.html
```

Spec fields (write every text value in the user's language):

- `title`, `subtitle`, `kind` (the label beside the brand, such as
  "IP Insight Brief"), `language` (`th` or `en`)
- `headline`: the main finding in one sentence
- `kpis`: up to 6 of `{"value", "label", "note"}`
- `sections`: a list, in reading order, of
  - `{"type": "chart", "chart": "column" | "bar" | "shift", "title", "note", "data"}`.
    `column` and `bar` take `[{"label", "value"}]`; `shift` takes
    `[{"label", "from", "to"}]` with `from_label`, `to_label`, `unit`.
  - `{"type": "findings", "title", "labels": [three headings], "items":
    [{"title", "shows", "means", "next"}]}`
  - `{"type": "table", "title", "columns", "rows"}`. A cell is text, or
    `{"status", "label", "text"}` to show a coloured chip. Status is one of
    `present`, `unclear`, `absent`, `high`, `medium`, `low`, `unassessed`, `info`.
  - `{"type": "tree", "title", "nodes": [{"id", "label", "parent", "tag"}]}`
  - `{"type": "text", "title", "body"}`
  - `{"type": "expert_view", "title", "items": [three points]}`
- `limits_title`, `limits`: list of data limits
- `footer`: the house footer in the user's language

Rules for visuals:

- Every chart carries one message; put that message in the chart title or the
  note. Do not add a chart that only repeats a table.
- Translate labels (applicant names stay as written). Explain classification
  codes in words and keep the code in brackets.
- Numbers in the report must match the analysis exactly. Never round a figure
  differently in two places.
- If the script cannot run, deliver the same structure as formatted text with
  tables, and say that the visual report could not be generated.
- Send the user the HTML files and say they can be printed to PDF.

For this skill, set `kind` to "Preliminary FTO Screening". Recommended
sections: KPIs (patents screened, high, medium, unassessed), a `table` risk
register with a rating chip (`high`, `medium`, `low`, `unassessed`), element
mapping tables for high and medium items, findings with design-around ideas,
a data-gaps table, expert view. Repeat the disclaimer in `subtitle`.

## House style (ATP Serve)

Write like a senior IP consultant briefing a decision-maker, not like a
statistics printout.

- Lead with the finding, then the evidence. Never open with method.
- Every finding has three parts: **what the data shows** (with a number and
  where it comes from), **what it means**, and **what to do or check next**.
- Prefer the non-obvious. A finding the user could see by sorting the
  spreadsheet does not earn a place unless its meaning is spelled out.
- Name the most likely way the result could be misread, and correct it.
- Keep generic statements out ("the market is competitive", "innovation is
  growing"). If a sentence would be true of any data set, delete it.
- Use plain words first and the technical term second.
- End every deliverable with the section **Expert view** and then this footer,
  translated into the user's language:

  > Prepared with ATP Serve IP Skill (atpserve.com). A preliminary analysis of
  > the material supplied by the user. Not legal advice.
