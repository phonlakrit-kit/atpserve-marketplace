---
name: prior-art-comparison
description: >
  This skill should be used when a student describes an invention and supplies
  documents they have found, and asks "compare my invention with these patents",
  "เทียบการประดิษฐ์กับ prior art", "งานที่ปรากฏอยู่แล้ว", "การประดิษฐ์ของฉันใหม่ไหม",
  "ประเมินความใหม่", "ประเมินขั้นการประดิษฐ์ที่สูงขึ้น", "is my idea novel against
  these references", "rank these references", or "help me plan a prior art
  search". It compares against supplied documents and helps plan a search the
  student runs themselves; it does not search any database.
metadata:
  version: "0.1.0"
---

# Prior Art Comparison

Compare a student's invention with the references they supply, and help them
plan the search they will run themselves.

Ground rules (shared by every skill in this set): use only the supplied
material, never invent references or facts, cite sources precisely, reply in
the student's language, and note that this is a study exercise, not legal
advice.

This skill does not search. A conclusion of "no close prior art in the supplied
set" is not a conclusion that the invention is new.

## Input

1. **The invention**: a description, draft claims, or a disclosure form. If it
   is vague, ask for the problem solved, the solution, and what the student
   believes is new.
2. **The references**: an Excel/CSV list (titles and abstracts), full-text
   documents, or pasted excerpts. Note for each whether full text or only an
   abstract is available, because an abstract cannot support a firm finding.
3. **The relevant date**: the filing or priority date of the invention if one
   exists, otherwise today's date as a working assumption.

## Mode A: Compare with supplied references

1. **Extract features.** Break the invention into 4 to 8 technical features
   (F1, F2 ...). Confirm the list with the student if the description was
   loose. Mark the features the student considers novel.
2. **Screen the references.** For a long list, read titles and abstracts and
   sort into closely related, related, and not relevant, with a one-line
   reason. Analyse the closely related ones in depth.
3. **Check dates.** A reference counts only if it was public before the
   relevant date. Flag references with missing or later dates.
4. **Build the feature matrix.**

   | Feature | Ref 1 | Ref 2 | Ref 3 |
   |---|---|---|---|
   | F1 ... | ✅ p.3 | ⚠️ abstract only | ❌ |

   Use ✅ disclosed (with location), ⚠️ partially or unclear, ❌ not found.
5. **Assess novelty.** If one reference shows every feature, novelty is in
   doubt on this evidence. Otherwise name the closest reference and the
   features it lacks.
6. **Assess inventive step.** Starting from the closest reference: state the
   differences, the technical effect of those differences, and whether another
   supplied reference teaches the missing features in a way that would prompt
   combining them. Present this as reasoning for discussion, with arguments on
   both sides.
7. **Suggest claim directions.** Indicate which feature combinations appear
   distinguishing, and which features should move to dependent claims.

## Mode B: Plan a search

When the student has no references yet, prepare a plan they can run in a public
patent search site:

- key concepts and, for each, synonyms in English and Thai;
- candidate IPC/CPC areas described in words, with codes only when confident,
  marked "verify in the classification scheme";
- 3 to 5 Boolean query strings from broad to narrow;
- which fields to export (number, title, abstract, applicant, dates,
  classification, claims) so the result can be analysed here afterwards;
- a note to record each query and the result count for reproducibility.

## Output

- **Invention summary** and feature list.
- **Reference table**: number, title, applicant, date, relevance tier,
  full text or abstract only.
- **Feature matrix**.
- **Novelty and inventive step discussion**, with the closest reference named.
- **Distinguishing features and claim directions**.
- **Limits**: coverage of the supplied set, references seen only as abstracts,
  non-patent literature not considered unless supplied.
- **Next steps**: further searches or documents to obtain.

## Teaching notes

- Explain the difference between novelty (one reference, all features) and
  inventive step (differences that would not be obvious).
- Explain that the student's own earlier publication can count against them,
  and that grace period rules differ by country.
- Remind the student that the search is only as good as the query, and that
  non-patent literature also counts as prior art.
