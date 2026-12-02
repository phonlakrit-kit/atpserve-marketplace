---
name: patent-data-analysis
description: >
  This skill should be used when a user provides an Excel or CSV file of
  patent records and asks to "analyze this patent file", "วิเคราะห์ไฟล์ excel
  สิทธิบัตร", "ทำ patent landscape จากไฟล์นี้", "สรุปข้อมูลสิทธิบัตร", "หาแนวโน้มการยื่นจด",
  "ใครเป็นผู้ขอรายใหญ่", "หา white space", "make a patent landscape from my data",
  "top assignees", "filing trend", or wants charts and statistics from their
  own patent list. Works only on the supplied file; no external database.
metadata:
  version: "0.1.0"
---

# Patent Data Analysis from a User's File

Turn a user's patent list (Excel or CSV) into a landscape analysis: who
files, when, where, in which technology, and where the gaps are.

Ground rules (shared by every skill in this set): use only the supplied data,
never invent facts, cite file and row, state sample limits, reply in the
user's language, and note that this is a preliminary analysis, not legal advice.

## Step 1: Confirm the input

- Confirm a file is attached. If not, ask for it.
- Ask (once, briefly) what the file represents if the user has not said: the
  search query or topic, the database it came from, and the date of export.
  Continue without the answer if the user does not know, and record
  "provenance unknown" in the limitations.

## Step 2: Profile the file

Run the bundled profiler. It reads the file, finds the header row, maps columns
to standard fields (Thai and English names), and prints statistics as JSON.

```bash
python3 "<this skill's directory>/scripts/patent_data_profile.py" "<path to file>"
```

Options:

- `--sheet "<name>"` to choose a sheet (default: the sheet with the most rows).
- `--map '{"assignee": "Owner name"}'` to force a column for a field when
  automatic mapping is wrong or missing.
- `--top 20` to change how many items each ranking returns.

If the script cannot run (no Python, or a missing library), do the same steps
by hand with whatever spreadsheet tools are available: read the header, map the
columns using `references/column-mapping.md`, then count.

## Step 3: Check the mapping with the user

Show a short table: standard field, the column it was mapped to, and percent of
rows filled. List the columns that were not mapped. Ask the user to correct
any wrong mapping, then rerun with `--map`. Do not ask if the mapping is
obviously right.

Flag data quality issues before analysing:

- duplicate publication numbers (the script reports the count);
- several family members of the same invention counted separately;
- fields with a high share of empty cells;
- assignee names written in several ways (the script only trims and uppercases;
  propose merges such as "ABC CO LTD" and "ABC COMPANY LIMITED" and ask before
  merging);
- recent years that are incomplete because applications publish about 18 months
  after filing.

## Step 4: Read the numbers like a consultant

The profiler output has two layers. The top level gives counts (years,
applicants, countries, classifications, status). The `insights` block gives
derived signals: trend change between the last three complete years and the
three before, applicant types, new entrants, a profile of each leading
applicant (years active, countries, technology mix, status mix, countries not
filed in), co-applications, classification momentum (rising and fading
shares), and records no longer in force by status wording.

Read `references/expert-playbook.md` now. It explains what each signal usually
means and the traps in reading it. Then look for findings in this order, and
keep only those the data supports:

1. **Shape of activity**: growing, flat, or declining, judged on complete years
   only. If the total is flat, check whether the mix underneath is moving.
2. **Shift in technology**: which areas are gaining and losing share. Explain
   each leading code in plain words; if unsure of a code's meaning, say so.
3. **Who is moving**: leaders that have slowed, applicants that have stopped,
   and new entrants. A stopped applicant with lapsed rights is a different
   story from an active one.
4. **Where protection is and is not**: home-only filers, applicants filing
   abroad, and markets nobody has filed in.
5. **Who works with whom**: co-applications between companies and research
   bodies.
6. **Rights no longer in force**: how many, whose, in which technology. Treat
   as leads to verify, never as "free to use".
7. **White space**: combinations of technology and geography with few records.
   State these as hypotheses, since a gap can come from the search query.

For sub-area grouping beyond classification codes, read titles and abstracts
and propose 3 to 6 groups, showing the keyword rule used for each.

Open the underlying rows for anything surprising before reporting it.

## Step 5: Deliver an IP Insight Brief

Structure (headings in the user's language):

- **Headline**: one sentence a busy reader could repeat. It states the main
  finding, not the topic.
- **Numbers to know**: 4 to 6 figures in a compact table, each with a
  one-line reading.
- **Key findings**: 4 to 6, ranked by importance, each as *what the data
  shows / what it means / what to do next*.
- **Charts**: draw them when a charting tool is available. Choose charts that
  carry a finding (for example, share shift by technology), not just counts.
- **Player notes**: one or two lines on each leading applicant, describing its
  posture in words (expanding abroad, home-only, exited, new specialist).
- **Opportunities and cautions**: white space hypotheses and risks.
- **Data and limits**: file, sheet, records, date range, provenance, column
  mapping issues, incomplete years, and what the file cannot tell.
- **Expert view** (always last, three short bullets):
  1. the single most important point for a decision;
  2. the easiest way to misread this result;
  3. the next step an IP consultant would take, and what it would need.

If the user asks for a file, save tables to Excel and the brief to a document.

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

For this skill, pass the profiler output to the report builder with
`--profile profile.json` and include `{"type": "auto_charts"}` in `sections`
to get default charts (filings per year, technology shift, leading applicants,
countries, status). Prefer writing explicit chart sections with translated
labels when time allows. Recommended order: column chart of filings, shift
chart of technology mix, findings, applicant and country bars, player table
with a status chip for each applicant's posture, expert view.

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
