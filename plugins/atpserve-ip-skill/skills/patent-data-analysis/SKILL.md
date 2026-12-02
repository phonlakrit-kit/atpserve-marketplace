---
name: patent-data-analysis
description: >
  This skill should be used when a student provides an Excel or CSV file of
  patent records and asks to "analyze this patent file", "วิเคราะห์ไฟล์ excel
  สิทธิบัตร", "ทำ patent landscape จากไฟล์นี้", "สรุปข้อมูลสิทธิบัตร", "หาแนวโน้มการยื่นจด",
  "ใครเป็นผู้ขอรายใหญ่", "หา white space", "make a patent landscape from my data",
  "top assignees", "filing trend", or wants charts and statistics from their
  own patent list. Works only on the supplied file; no external database.
metadata:
  version: "0.1.0"
---

# Patent Data Analysis from a Student's File

Turn a student's patent list (Excel or CSV) into a landscape analysis: who
files, when, where, in which technology, and where the gaps are.

Ground rules (shared by every skill in this set): use only the supplied data,
never invent facts, cite file and row, state sample limits, reply in the
student's language, and note that this is a study exercise, not legal advice.

## Step 1: Confirm the input

- Confirm a file is attached. If not, ask for it.
- Ask (once, briefly) what the file represents if the student has not said: the
  search query or topic, the database it came from, and the date of export.
  Continue without the answer if the student does not know, and record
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

## Step 3: Check the mapping with the student

Show a short table: standard field, the column it was mapped to, and percent of
rows filled. List the columns that were not mapped. Ask the student to correct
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

## Step 4: Analyse

Use whichever of these the data supports. Skip a dimension when its field is
missing and say so.

1. **Filing trend**: records per year (application year, else priority year,
   else publication year; say which was used). Describe rising, flat, or
   falling periods and any spikes.
2. **Applicants**: top applicants and their share. Judge concentration: share
   of the top 1, top 5, and top 10. Note universities, research institutes,
   and individuals separately from companies where names make it clear.
3. **Geography**: filing offices or countries. Point out where protection is
   sought and where it is absent.
4. **Technology**: top IPC/CPC subclasses and groups. Explain each leading code
   in plain words; if unsure of a code's meaning, say so rather than guess.
5. **Legal status**: counts by status as written in the file. Do not translate
   unknown status codes into "active" or "expired" without a legend.
6. **Applicant by year**: for the top applicants, when they were active.
7. **White space**: technology or geography combinations that look feasible but
   have few records. Present these as hypotheses to verify, since a gap can
   come from the search query rather than the market.

For sub-area grouping beyond classification codes, read titles and abstracts
and propose 3 to 6 groups. Show the keyword rule used for each group so the
student can reproduce it.

## Step 5: Deliver

Give the student a report with:

- **Summary**: 4 to 5 findings, each with a number from the data.
- **Data set**: file, sheet, number of records, date range, provenance.
- **Top applicants table**: rank, applicant, records, share, focus.
- **Filing trend**: a chart plus a short narrative.
- **Geography and technology tables**.
- **White space hypotheses**.
- **Notable records**: 3 to 5 rows worth reading in full, with the reason.
- **Limitations**: what the file does not cover and data quality caveats.
- **Next questions**: 2 or 3 things the student could investigate next.

Draw charts when a charting tool is available (bar for rankings, line or bar
for years). If the student asks for a file, save tables to Excel and the report
to a document.

## Teaching notes

- Explain that counts depend on the search query and on whether rows are
  documents or families.
- Explain that the number of patents measures filing activity, not quality or
  market share.
- Encourage the student to state a question before reading the charts, and to
  check any surprising result by opening the underlying rows.
