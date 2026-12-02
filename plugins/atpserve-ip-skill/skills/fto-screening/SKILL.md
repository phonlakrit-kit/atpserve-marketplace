---
name: fto-screening
description: >
  This skill should be used when a student describes a product or process and
  supplies a set of patents, and asks for "FTO", "freedom to operate",
  "ตรวจ FTO เบื้องต้น", "ผลิตภัณฑ์นี้เสี่ยงละเมิดสิทธิบัตรไหม", "วิเคราะห์ความเสี่ยงการละเมิด",
  "does my product risk infringing these patents", "which of these patents
  block us", or "design around". It is a preliminary classroom screening of the
  supplied patents only; it does not search any database and is not a legal
  opinion.
metadata:
  version: "0.1.0"
---

# Preliminary FTO Screening

Screen a student's product or process against the patents they supply, and
produce a risk register with reasons.

Ground rules (shared by every skill in this set): use only the supplied
material, never invent patent facts or legal status, cite sources precisely,
reply in the student's language.

State clearly at the start and end of the output: this is a classroom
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
   list with the student when the description leaves gaps.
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

## Teaching notes

- Explain that FTO concerns other people's patents, while patentability
  concerns the student's own invention. Having a patent does not give freedom
  to operate.
- Explain territoriality and that only in-force claims matter.
- Explain that pending applications can change scope before grant.
- Never state "this product infringes" or "this product is clear". Describe
  how the elements map on the supplied evidence.
