# -*- coding: utf-8 -*-
"""
RoW Guild War Clipboard Watcher
เปิดสคริปต์นี้ทิ้งไว้ในเครื่อง แล้วกด Export Main / Export Sub ในเกมได้เลย
สคริปต์จะจับข้อมูลจาก Clipboard แยกบ้านบน/ล่าง อัตโนมัติ ตรวจจับแมตช์ซ้ำ
และบันทึกลงไฟล์ data.js ให้ทันที!
"""
import json
import os
import sys
import time
import tkinter as tk

try:
    import winsound
    def beep(freq=880, dur=120):
        winsound.Beep(freq, dur)
except Exception:
    def beep(freq=880, dur=120):
        pass

DIR = os.path.dirname(os.path.abspath(__file__))
DATA_JS = os.path.join(DIR, "data.js")
PALETTE = ["#2b9be6", "#e25f72", "#d49d2a", "#2a9d68", "#8b5cf6", "#f97316", "#06b6d4", "#ec4899"]

def norm_guild(g):
    return str(g or "").strip().rstrip("=").lower()

def pair_key(g1, g2):
    return "|".join(sorted([norm_guild(g1), norm_guild(g2)]))

def load_data():
    with open(DATA_JS, "r", encoding="utf-8") as f:
        raw = f.read()
    j = raw.split("window.ROW_DATA = ", 1)[1].rstrip().rstrip(";")
    return json.loads(j)

def save_data(data):
    with open(DATA_JS, "w", encoding="utf-8") as f:
        f.write("window.ROW_DATA = ")
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

def parse_tsv(text):
    rows = []
    for line in text.splitlines():
        if "\t" not in line:
            continue
        p = line.split("\t")
        if len(p) < 15:
            continue
        g = p[0].strip().rstrip("=")
        if not g or g == "Guild":
            continue
        try:
            rows.append({
                "guild": g,
                "player": p[1].strip(),
                "job": p[2].strip(),
                "k": int(p[3]),
                "a": int(p[4]),
                "pdmg": int(p[5]),
                "bdmg": int(p[6]),
                "heal": int(p[7]),
                "endure": int(p[8]),
                "deaths": int(p[9]),
                "revive": int(p[10]),
                "monster": int(p[11]),
                "flag": int(p[12]),
                "bkill": int(p[13]),
                "bdmg_boss": int(p[14]),
            })
        except ValueError:
            continue
    return rows

def get_clipboard(root):
    try:
        return root.clipboard_get()
    except tk.TclError:
        return ""

def main():
    if not os.path.exists(DATA_JS):
        print(f"ไม่พบไฟล์ {DATA_JS}")
        sys.exit(1)

    root = tk.Tk()
    root.withdraw()

    print("=" * 60)
    print("  RoW Guild War Clipboard Watcher (RUNNING...)")
    print(f"  Output: {DATA_JS}")
    print("  Usage:  Click 'Export Main' / 'Export Sub' in game!")
    stages = [
        ("1", "r64", "Round 64"),
        ("2", "r16", "Round 16"),
        ("3", "quota", "World Quota"),
        ("4", "world_group", "World Group"),
        ("5", "world_ko", "World Knockout"),
        ("6", "world_final", "World Final"),
    ]
    print("  Select Stage:")
    for num, sid, label in stages:
        print(f"    [{num}] {label} ({sid})")
    choice = input("  Enter number (1-6, default=1): ").strip() or "1"
    stage_map = {num: (sid, label) for num, sid, label in stages}
    stage_id, stage_label = stage_map.get(choice, ("r64", "Round 64"))
    print(f"  Active Stage: [{stage_label}] ({stage_id})")
    print("  Stop:   Press Ctrl+C or close this window")
    print("=" * 60)

    last_text = get_clipboard(root)
    pending = {}  # pair_key -> {"guilds": [g1, g2], "top": rows, "bottom": rows}

    while True:
        try:
            root.update()
            text = get_clipboard(root)
            if text and text != last_text:
                last_text = text
                if "Guild\tPlayer\tJob" in text or text.count("\t") >= 14:
                    rows = parse_tsv(text)
                    guilds = []
                    for r in rows:
                        if r["guild"] not in guilds:
                            guilds.append(r["guild"])
                    if len(rows) >= 2 and len(guilds) >= 2:
                        g1, g2 = guilds[0], guilds[1]
                        key = f"{stage_id}::{pair_key(g1, g2)}"
                        is_top = sum(r["bdmg"] for r in rows) > 0
                        field_name = "บ้านบน (Main)" if is_top else "บ้านล่าง (Sub)"

                        data = load_data()
                        existing_keys = {f"{m.get('stage','r64')}::{pair_key(m['guilds'][0], m['guilds'][1])}" for m in data["matches"]}
                        if key in existing_keys:
                            print(f"[SKIP DUPLICATE] [{stage_label}] {g1} vs {g2} [{field_name}] (already in data.js)")
                            beep(350, 150)
                        else:
                            if key not in pending:
                                pending[key] = {"guilds": [g1, g2], "top": None, "bottom": None}
                            if is_top:
                                pending[key]["top"] = rows
                            else:
                                pending[key]["bottom"] = rows

                            p = pending[key]
                            if p["top"] is not None and p["bottom"] is not None:
                                match_id = f"{stage_id}_{norm_guild(g1)}_{norm_guild(g2)}_{int(time.time())}"
                                data["matches"].append({
                                    "id": match_id,
                                    "stage": stage_id,
                                    "title": f"{p['guilds'][0]} vs {p['guilds'][1]}",
                                    "guilds": p["guilds"],
                                    "top": p["top"],
                                    "bottom": p["bottom"],
                                })
                                for g in p["guilds"]:
                                    if g not in data["guilds"]:
                                        data["guilds"].append(g)
                                        data["guildColors"][g] = PALETTE[len(data["guilds"]) % len(PALETTE)]
                                save_data(data)
                                print(f"[SAVED] [{stage_label}] {p['guilds'][0]} vs {p['guilds'][1]} (TOP {len(p['top'])} / BOT {len(p['bottom'])}) -> data.js")
                                beep(1046, 120)
                                beep(1318, 180)
                                del pending[key]
                            else:
                                wait_for = "BOT (Export Sub)" if is_top else "TOP (Export Main)"
                                print(f"[CAPTURED { 'TOP' if is_top else 'BOT' }] {g1} vs {g2} ({len(rows)} rows) - waiting for {wait_for}...")
                                beep(784, 100)
        except KeyboardInterrupt:
            print("\nStopped.")
            break
        except Exception as e:
            print(f"[ERROR] {e}")
        time.sleep(0.6)

if __name__ == "__main__":
    main()
