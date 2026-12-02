---
name: claim-analysis
description: >
  This skill should be used when a user provides patent claims (pasted text,
  PDF, or Word) and asks to "analyze these claims", "วิเคราะห์ข้อถือสิทธิ",
  "แยกองค์ประกอบข้อถือสิทธิ", "ข้อถือสิทธินี้คุ้มครองอะไร", "ขอบเขตกว้างหรือแคบ",
  "parse the claims", "what does claim 1 cover", "which claims are independent",
  "review my draft claims", or wants a claim dependency map. Works only on the
  supplied text; no external database.
metadata:
  version: "0.1.0"
---

# Claim Analysis

Parse and interpret patent claims that the user supplies, and explain the
scope in plain language.

Ground rules (shared by every skill in this set): use only the supplied
material, never invent claim text or patent facts, cite claim numbers, reply in
the user's language, and note that this is a preliminary analysis, not legal
advice.

## Input

Accept claims as pasted text or as a PDF/Word document. Ask for the description
too when a term needs interpretation; without it, state that interpretation
relies on the ordinary meaning of the words.

If only a patent number is given, explain that this plugin has no database
access and ask the user to paste the claims or attach the document.

Quote claim language exactly as supplied. If the text is in Thai, analyse it in
Thai and do not silently translate claim terms; offer an English gloss next to
the original when helpful.

## Process

1. **Inventory the claims.** List every claim with its type: independent or
   dependent, and its category (product, apparatus, system, method, process,
   use, composition). Note the total and the number of independent claims.
2. **Build the dependency map.** Show which claims depend on which, as an
   indented tree. Flag multiple dependencies and any reference to a claim that
   does not exist.
3. **Break each independent claim into elements.** Label them 1[pre], 1[a],
   1[b], and so on. Identify the preamble, the transition phrase, and each body
   element. One element per row.
4. **Interpret each element.** State in plain words what it requires. Mark
   terms that are broad, narrow, functional ("means for", "configured to"),
   relative ("substantially", "about"), or unclear. Point to the description
   passage that supports a reading, if the description was supplied.
5. **Assess scope.** Explain what makes the claim broad or narrow: number of
   elements, open or closed transition, specific numerical ranges, functional
   language. Identify the element most likely to be the point of novelty and
   say why this is an inference.
6. **Summarise the dependent claims.** Group them by what they add (materials,
   dimensions, steps, use cases) and note which form useful fallback positions.
7. **Check for drafting issues** when the claims are the user's own draft:
   missing antecedent basis ("the sensor" with no earlier "a sensor"),
   inconsistent terms, unsupported features, unclear relationships between
   elements, a claim that mixes product and method features, and elements that
   are not essential and could be moved to a dependent claim.

## Output

- **Overview**: document identified as supplied (number, title if given), claim
  count, independent claims.
- **Dependency tree**.
- **Element table** for each independent claim:

  | Element | Claim language (exact) | Plain meaning | Notes |
  |---|---|---|---|

- **Scope assessment**: breadth, key limiting elements, likely point of novelty.
- **Dependent claim summary**.
- **Drafting observations** (for user drafts), each with a suggested fix.
- **Questions for further study**: 2 or 3 points the user should check in
  the description or prosecution history.

## Expert lens

Apply these practitioner tests and report the ones that matter:

- **Weakest element test**: which single element could a competitor leave out
  or replace to fall outside the claim? That element sets the real scope.
- **Unnecessary limitations**: features in the independent claim that the
  invention does not need in order to work. Each one narrows the claim for no
  benefit and belongs in a dependent claim.
- **Detectability**: could the owner tell from a product on the market that
  the claim is being used? Claims on internal processing steps are hard to
  enforce.
- **Who performs the steps**: a method claim whose steps are split between
  different parties (user, server, supplier) is hard to assert against any one
  of them.
- **Category coverage**: is the same idea protected as a product, a method,
  and a use where possible?
- **Fallback ladder**: do the dependent claims form sensible retreat positions
  if the independent claim is found too broad?

## Explaining the result

- Remind the user that every element of a claim must be present for literal
  infringement, so more elements means a narrower claim.
- Explain the effect of "comprising" versus "consisting of".
- Do not state whether a claim is valid or infringed. Explain what would need
  to be compared, and direct the user to `claim-chart`,
  `prior-art-comparison`, or `fto-screening`.
- Do not estimate expiry or legal status from the claims alone.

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

For this skill, set `kind` to "Claim Analysis". Recommended sections: KPIs
(total claims, independent claims, elements in the main claim), a `tree`
section for the dependency map (tag independent claims `independent`), one
`table` per independent claim with the element breakdown and a chip in the
notes column for broad (`unclear`), narrow (`absent`) or clear (`present`)
terms, findings for the scope assessment, expert view.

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
