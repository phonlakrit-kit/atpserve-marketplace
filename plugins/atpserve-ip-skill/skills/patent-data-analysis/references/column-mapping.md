# Column Mapping Reference

Patent exports name their columns differently. Map each column to one standard
field. The bundled script applies these patterns automatically (case and
punctuation are ignored); use this table when mapping by hand or when choosing
a `--map` override.

| Standard field | Typical English names | Typical Thai names |
|---|---|---|
| `publication_number` | Publication Number, Patent Number, Pub. No., Document No., Display Key, Patent ID, ID | เลขที่ประกาศโฆษณา, เลขที่สิทธิบัตร, เลขที่เอกสาร |
| `application_number` | Application Number, Appl. No., Filing Number | เลขที่คำขอ |
| `title` | Title, Invention Title | ชื่อการประดิษฐ์, ชื่อเรื่อง, ชื่อที่แสดงถึงการประดิษฐ์ |
| `abstract` | Abstract, Summary | บทคัดย่อ, บทสรุปการประดิษฐ์ |
| `claims` | Claims, First Claim, Independent Claims | ข้อถือสิทธิ |
| `assignee` | Assignee, Applicant, Current Assignee, Original Assignee, Owner, Proprietor | ผู้ขอ, ผู้ขอรับสิทธิบัตร, ผู้ทรงสิทธิ, เจ้าของ |
| `inventor` | Inventor, Inventors | ผู้ประดิษฐ์, ผู้ออกแบบ |
| `application_date` | Application Date, Filing Date, Filed | วันยื่นคำขอ, วันที่ยื่น, วันขอ |
| `priority_date` | Priority Date, Earliest Priority Date | วันที่ถือสิทธิ, วันบุริมสิทธิ |
| `publication_date` | Publication Date, Published | วันประกาศโฆษณา, วันที่ประกาศ |
| `grant_date` | Grant Date, Issue Date | วันออกสิทธิบัตร, วันรับจดทะเบียน, วันที่จดทะเบียน |
| `country` | Country, Authority, Jurisdiction, Office, Publication Country | ประเทศ, สำนักงาน |
| `ipc` | IPC, IPC Main, International Classification | สัญลักษณ์จำแนกการประดิษฐ์ระหว่างประเทศ, IPC |
| `cpc` | CPC, Cooperative Classification | CPC |
| `legal_status` | Legal Status, Status, Simple Legal Status | สถานะ, สถานะทางกฎหมาย, สถานะคำขอ |
| `family_id` | Family ID, INPADOC Family, Simple Family | เลขที่ตระกูล |
| `cited_by_count` | Cited By Count, Forward Citations, Times Cited | จำนวนการอ้างอิง |
| `patent_type` | Type, Patent Type, Kind | ประเภท, ประเภทคำขอ |

## Rules of thumb

- When two columns could fit one field (for example "Current Assignee" and
  "Original Assignee"), prefer the current one and tell the student.
- When there is no country column, the office is taken from the first two
  letters of the publication number if they are letters.
- When there is no application date, use the priority date, then the
  publication date, and say which year basis was used.
- Cells holding several values are split on `;`, `|`, and line breaks. Commas
  are not split for names because company names often contain commas.
- Dates are parsed from common formats, including Buddhist Era years (a year
  above 2400 is converted by subtracting 543).
- Classification codes are reduced to subclass level (first four characters,
  such as `B64U`) for the top-level ranking, and kept in full for the detailed
  ranking.
