# Myst Guild War Analytics

เว็บสรุปและวิเคราะห์สถิติ Guild War เฉพาะกิลด์ **Myst** ข้ามทั้ง 3 แมตช์:
- **vs MOOBINx** (บ้านบน 60 คน / บ้านล่าง 87 คน)
- **vs LegendArmy** (บ้านบน 60 คน / บ้านล่าง 88 คน)
- **vs OrcOrcOrc** (บ้านบน 60 คน / บ้านล่าง 87 คน)

## ฟีเจอร์
- หน้าภาพรวม **Top 5** แยกบ้านบน–บ้านล่าง (ตีคน / ตีป้อม / CC)
- ตารางสถิติครบทุกคอลัมน์ (สลับโหมดย่อ K/A/Dmg ↔ โหมดเต็ม 14 ค่าได้)
- ค้นหาผู้เล่น, กรองตามอาชีพ/แนวทางการเล่น, คลิกหัวคอลัมน์เพื่อเรียงลำดับ
- หน้าค้นหาและเปรียบเทียบผู้เล่นข้ามทั้ง 3 แมตช์
- หน้าสรุป **A4 แนวนอน 1 หน้าจบ** พร้อมพิมพ์เป็น PDF (`myst_a4_summary.html`)
- ไอคอนอาชีพจาก `https://roworlddb.com/sea`

## Deploy ขึ้น GitHub Pages
1. สร้าง repository ใหม่บน GitHub (เช่น `myst-war-report`)
2. Push โค้ดขึ้น branch `main`:
   ```bash
   git remote add origin https://github.com/<USERNAME>/myst-war-report.git
   git push -u origin main
   ```
3. ไปที่ **Settings → Pages → Branch: `main` / `(root)` → Save**
4. รอ ~1 นาที เว็บจะเปิดใช้งานที่ `https://<USERNAME>.github.io/myst-war-report/`
