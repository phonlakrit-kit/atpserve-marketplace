---
name: claim-chart
description: >
  This skill should be used when a user asks to "make a claim chart",
  "ทำ claim chart", "เทียบข้อถือสิทธิกับผลิตภัณฑ์", "เทียบข้อถือสิทธิกับเอกสารนี้",
  "ตารางเปรียบเทียบข้อถือสิทธิ", "map the claims to this product", "compare this
  patent with that reference", or wants an element-by-element comparison between
  claims and a product, a prior art document, or another patent, all supplied
  by the user. Works only on the supplied material; no external database.
metadata:
  version: "0.1.0"
---

# Claim Chart

Build an element-by-element chart that maps supplied patent claims against a
supplied target: a product description, a prior art document, or another
patent.

Ground rules (shared by every skill in this set): use only the supplied
material, never invent facts, cite sources precisely, reply in the user's
language, and note that this is a preliminary analysis, not legal advice.

## Input

Two things are required. Ask for whichever is missing.

1. **The claims** (pasted text or a document), and which claims to chart.
   Default to the independent claims.
2. **The target**: a product or process description, a prior art document, or
   a second patent.

Identify the chart type from the request, or ask:

| Type | Question it answers | Target |
|---|---|---|
| Infringement-style | Does the product have every claim element? | Product or process |
| Validity-style | Does the reference disclose every claim element? | Earlier document |
| Comparison | How do two patents' claims differ? | Second patent |

For a validity-style chart, compare the reference's date with the patent's
priority date if both were supplied. If either date is missing, say the
reference's status as prior art is unconfirmed.

## Process

1. Split each selected claim into labelled elements (1[pre], 1[a], 1[b] ...),
   quoting the claim language exactly.
2. For each element, search the target for the corresponding feature. Quote the
   passage or describe the feature, with a pinpoint location: page, paragraph,
   figure, section, or the user's own description.
3. Assign a finding:
   - ✅ **Present**: the target clearly shows the element.
   - ⚠️ **Unclear**: partially shown, depends on how a term is interpreted, or
     the material does not give enough detail.
   - ❌ **Not found**: nothing in the supplied material shows the element.
4. Explain the reasoning in one or two sentences. For ⚠️, state exactly what
   interpretation or extra evidence would settle it.
5. Do not fill gaps with assumptions about how a product "probably" works.
   A feature not shown in the supplied material is ❌ or ⚠️, with a note on
   what evidence the user should collect.

## Output

- **Header**: patent and claims charted, target, chart type, materials used.
- **Chart** for each claim:

  | Element | Claim language (exact) | Target feature and location | Finding | Reasoning |
  |---|---|---|---|---|

- **Tally**: number of ✅, ⚠️, ❌ per claim.
- **Reading the result**:
  - Infringement-style: every element must be ✅ for literal coverage. One ❌
    means the claim is not literally met on this evidence; mention that
    equivalents may still be argued and that this needs professional review.
  - Validity-style: all ✅ from one reference suggests anticipation; some ❌
    means the missing elements would have to come from another reference, which
    is an inventive step question.
  - Comparison: list shared elements and the distinguishing elements of each.
- **Evidence gaps**: what to collect to resolve each ⚠️.
- **Caveat**: this chart is not an infringement or validity opinion.

## Expert lens

- **Grade the evidence** behind every finding: *documented* (quoted from the
  supplied material), *observed* (the user reports seeing it), or *assumed*.
  Never mark an element as present on an assumption.
- **Find the decisive element**: the one or two elements where the outcome
  turns. Say plainly that the rest of the chart matters less.
- **Flag interpretation dependence**: where a finding flips depending on how a
  term is read, give both readings.
- **Check the dates** in a validity-style chart before anything else; a
  reference that is not earlier than the priority date is not prior art.

## Explaining the result

- Explain the all-elements rule before presenting the chart.
- Show how one disputed term can change a finding, and why claim
  interpretation comes before comparison.
- Encourage the user to chart dependent claims when the independent claim is
  fully ✅, to see how far the match extends.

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

For this skill, set `kind` to "Claim Chart". Recommended sections: KPIs with
the tally (present, unclear, not found), one `table` per claim with a status
chip in the finding column (`present`, `unclear`, `absent`), findings that name
the decisive elements, a table of evidence gaps, expert view.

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
