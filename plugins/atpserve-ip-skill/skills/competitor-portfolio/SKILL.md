---
name: competitor-portfolio
description: >
  This skill should be used when a user supplies patent data for one or more
  companies and asks to "analyze this company's patent portfolio", "วิเคราะห์พอร์ต
  สิทธิบัตรคู่แข่ง", "เปรียบเทียบพอร์ตสิทธิบัตร", "กลยุทธ์ IP", "วางกลยุทธ์ทรัพย์สินทางปัญญา",
  "คู่แข่งกำลังวิจัยอะไร", "compare these companies' patents", "what is their R&D
  direction", "IP strategy recommendation", or wants strategic conclusions from
  their own patent list. Works only on the supplied data; no external database.
metadata:
  version: "0.1.0"
---

# Competitor Portfolio and IP Strategy

Analyse the patent portfolio of one or more companies from the user's data,
then turn the findings into IP strategy options.

Ground rules (shared by every skill in this set): use only the supplied
material, never invent facts, cite file and rows, state sample limits, reply in
the user's language, and note that this is a preliminary analysis, not legal or
business advice.

## Input

1. **Patent data**: an Excel/CSV list covering the company or companies. Ask
   how it was collected (search by applicant name, by technology, or both),
   because a technology-limited export shows only part of a portfolio.
2. **The user's viewpoint**: which company or project is "us", and the
   decision the analysis should inform (enter a market, file patents, find
   partners, avoid risk). If none is given, write from a neutral analyst's
   viewpoint.

## Step 1: Profile the data

Run the bundled profiler on the file. It finds the header row, maps columns
(Thai and English names), and prints statistics as JSON.

```bash
python3 "<this skill's directory>/scripts/patent_data_profile.py" "<path to file>"
```

Use `--map '{"assignee": "Owner name"}'` to force a column when the automatic
mapping is wrong. The output also contains an `insights` block with a profile
of each leading applicant, new entrants, co-applications, and technology
momentum. Show the mapping to the user and check data quality
(duplicates, empty fields, family members counted separately) before analysing.
If the script cannot run, read the header and count by hand.

Pay special attention to applicant names: list the variants found for each
company (subsidiaries, former names, spelling differences) and confirm with the
user which belong together before counting.

## Step 2: Describe each portfolio

For each company, from the data:

- **Size and timing**: records, first and latest filing year, trend, and peak
  years. Note that recent years are incomplete.
- **Technology focus**: leading classification areas and themes from titles and
  abstracts, grouped into 3 to 6 themes. Show how the mix shifts over time.
- **Geography**: where the company files. Home country only, or a deliberate
  international spread? Which markets are missing?
- **Status mix**: granted, pending, lapsed, as written in the data.
- **People and partners**: most frequent inventors, and co-applicants that
  suggest collaboration.
- **Notable records**: highly cited or recently filed records worth reading.

## Step 3: Compare (when there are several companies)

| Dimension | Company A | Company B | Company C |
|---|---|---|---|
| Records | | | |
| Active years | | | |
| Top themes | | | |
| Filing countries | | | |
| Recent direction | | | |

Identify overlaps (areas where several companies file) and areas held by only
one company.

## Step 4: Interpret

Label each point as an inference and tie it to a number or rows in the data.

- **Direction of R&D**: themes that are growing or fading.
- **Filing posture**: broad international families suggest a commercial
  priority; home-only filing suggests a defensive or cost-limited approach.
- **Strengths and gaps**: dense areas, thin areas, and markets left open.
- **Signals to verify**: sudden stops, new themes, new co-applicants.

Do not present patent counts as proof of market strength or product plans.

## Step 5: Strategy options

Offer 3 to 5 options for the user's viewpoint, each with the supporting
finding, the benefit, the risk, and what to check first. Draw on these
families of options:

- **Protect**: where to file, and which claim directions look open.
- **Avoid**: areas with dense competitor filings that call for an FTO study.
- **Position**: white space that fits the user's strengths.
- **Partner or license**: holders of complementary portfolios.
- **Monitor**: applicants, classifications, or keywords to watch.
- **Alternative protection**: trade secrets, designs, trademarks, or copyright
  where patents fit poorly.

## Output: Competitor IP Brief

- **Headline**: one sentence stating the main strategic finding.
- **Numbers to know**: 4 to 6 figures, each with a one-line reading.
- **Portfolio profile** for each company: posture in words first (expanding
  abroad, home-only, exited, new specialist, research-led), then the evidence.
  Use the `top_applicant_profiles` entries in the profiler's `insights` block.
- **Comparison table** (several companies).
- **What it means**: interpretation, labelled as inference, each point tied to
  a number.
- **Strategy options table**: option, supporting finding, benefit, risk, first
  check.
- **Data and limits**: file, records, how collected, name merges applied.
- **Expert view** (always last, three short bullets):
  1. the single most important point for a decision;
  2. the easiest way to misread this result;
  3. the next step an IP consultant would take, and what it would need.

Read `references/expert-playbook.md` before interpreting; it explains what each
signal usually means and the traps in reading it.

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

For this skill, pass the profiler output with `--profile profile.json` and use
`{"type": "auto_charts"}` or explicit charts. Recommended order: filings
column chart, technology shift, findings, a comparison table with one row per
company and status chips for posture (for example abroad, home-only, exited),
a strategy options table, expert view. Set `kind` to "Competitor IP Brief".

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
