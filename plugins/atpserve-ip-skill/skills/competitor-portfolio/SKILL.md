---
name: competitor-portfolio
description: >
  This skill should be used when a student supplies patent data for one or more
  companies and asks to "analyze this company's patent portfolio", "วิเคราะห์พอร์ต
  สิทธิบัตรคู่แข่ง", "เปรียบเทียบพอร์ตสิทธิบัตร", "กลยุทธ์ IP", "วางกลยุทธ์ทรัพย์สินทางปัญญา",
  "คู่แข่งกำลังวิจัยอะไร", "compare these companies' patents", "what is their R&D
  direction", "IP strategy recommendation", or wants strategic conclusions from
  their own patent list. Works only on the supplied data; no external database.
metadata:
  version: "0.1.0"
---

# Competitor Portfolio and IP Strategy

Analyse the patent portfolio of one or more companies from the student's data,
then turn the findings into IP strategy options.

Ground rules (shared by every skill in this set): use only the supplied
material, never invent facts, cite file and rows, state sample limits, reply in
the student's language, and note that this is a study exercise, not legal or
business advice.

## Input

1. **Patent data**: an Excel/CSV list covering the company or companies. Ask
   how it was collected (search by applicant name, by technology, or both),
   because a technology-limited export shows only part of a portfolio.
2. **The student's viewpoint**: which company or project is "us", and the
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
mapping is wrong. Show the mapping to the student and check data quality
(duplicates, empty fields, family members counted separately) before analysing.
If the script cannot run, read the header and count by hand.

Pay special attention to applicant names: list the variants found for each
company (subsidiaries, former names, spelling differences) and confirm with the
student which belong together before counting.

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

Offer 3 to 5 options for the student's viewpoint, each with the supporting
finding, the benefit, the risk, and what to check first. Draw on these
families of options:

- **Protect**: where to file, and which claim directions look open.
- **Avoid**: areas with dense competitor filings that call for an FTO study.
- **Position**: white space that fits the student's strengths.
- **Partner or license**: holders of complementary portfolios.
- **Monitor**: applicants, classifications, or keywords to watch.
- **Alternative protection**: trade secrets, designs, trademarks, or copyright
  where patents fit poorly.

## Output

- **Summary**: 4 to 5 findings with numbers.
- **Data set and method**: file, records, how collected, name merges applied.
- **Portfolio profile** for each company, with charts where a charting tool is
  available.
- **Comparison table**.
- **Interpretation**, labelled as inference.
- **Strategy options table**: option, supporting finding, benefit, risk, first
  check.
- **Limitations and next steps**.

## Teaching notes

- Explain why applicant name cleaning changes rankings.
- Explain the difference between counting documents and counting families.
- Ask the student which finding surprised them, and how they would verify it.
