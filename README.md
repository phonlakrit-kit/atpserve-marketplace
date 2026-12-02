# ATP Serve Marketplace

Marketplace ของปลั๊กอินและสกิล AI จาก ATP Serve สำหรับงานและการเรียนด้านทรัพย์สินทางปัญญา
ติดตั้งได้ทั้งใน Claude และ ChatGPT เพราะใช้รูปแบบสกิลมาตรฐานเดียวกัน (`SKILL.md`)

## ปลั๊กอินในชุดนี้

| ปลั๊กอิน | ทำอะไร |
|---|---|
| `atpserve-ip-skill` | สกิลวิเคราะห์ IP จากไฟล์ของผู้ใช้เอง เช่น Excel รายการสิทธิบัตร ข้อถือสิทธิ และ PDF ไม่เชื่อมต่อ API ภายนอก ดูรายละเอียดที่ [plugins/atpserve-ip-skill](plugins/atpserve-ip-skill/README.md) |

## ติดตั้งใน Claude

**แบบ marketplace (อัปเดตได้)**

1. เปิด Claude แล้วไปที่ Customize > Plugins
2. เลือก Add marketplace แล้วใส่ `phonlakrit-kit/atpserve-marketplace`
3. เลือก `atpserve-ip-skill` แล้วกด Install

เมื่อมีเวอร์ชันใหม่ ให้กด Update ที่ marketplace นี้ในหน้า Plugins

**แบบอัปโหลดไฟล์**

1. ดาวน์โหลด [`dist/atpserve-ip-skill.zip`](dist/atpserve-ip-skill.zip)
2. ไปที่ Customize > Plugins > Add > Upload plugin แล้วเลือกไฟล์

## ติดตั้งใน ChatGPT

**แบบปลั๊กอิน (ติดตั้งทุกสกิลพร้อมกัน บนบัญชีที่รองรับ)**

1. ดาวน์โหลด [`dist/atpserve-ip-skill.zip`](dist/atpserve-ip-skill.zip)
2. เปิดหน้า Plugins เลือก Add แล้วเลือก Upload plugin archive

**แบบสกิลทีละตัว**

1. ดาวน์โหลดไฟล์ zip ของสกิลที่ต้องการจากโฟลเดอร์ [`dist/skills`](dist/skills)
2. เปิดหน้า Skills เลือก Add แล้วเลือก Upload from your computer
3. เรียกใช้ด้วยการพิมพ์ `@` ตามด้วยชื่อสกิล หรือพิมพ์คำขอตามปกติ

**Codex และแอป ChatGPT บนเดสก์ท็อป**

```bash
codex plugin marketplace add phonlakrit-kit/atpserve-marketplace
codex plugin add atpserve-ip-skill@atpserve-marketplace
```

เมนูและแผนบริการที่รองรับอาจเปลี่ยนตามเวอร์ชันของแต่ละแอป

## โครงสร้าง

```
.claude-plugin/marketplace.json    รายการปลั๊กอินสำหรับ Claude
.agents/plugins/marketplace.json   รายการปลั๊กอินสำหรับ ChatGPT และ Codex
plugins/atpserve-ip-skill/         ตัวปลั๊กอิน (manifest สองแบบ และโฟลเดอร์ skills)
dist/                              ไฟล์ zip พร้อมอัปโหลด
scripts/build_dist.sh              สร้างไฟล์ใน dist ใหม่หลังแก้สกิล
```

## ข้อจำกัด

เป็นเครื่องมือเพื่อการเรียนและการวิเคราะห์เบื้องต้น ไม่ใช่คำปรึกษาทางกฎหมาย
