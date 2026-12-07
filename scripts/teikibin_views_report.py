#!/usr/bin/env python3
"""定期便の閲覧数を集計する。

docs/teikibin_views.csv (インサイト画面のスクリーンショットから手入力) を読み、
分類別の件数・中央値・最大を出す。閲覧数は投稿から日が浅いほど小さいため、
経過日数が MIN_DAYS 未満の行は集計から外す。

使い方:
  python3 scripts/teikibin_views_report.py            # 全期間
  python3 scripts/teikibin_views_report.py --since 2026-12-01
"""
import argparse, csv, os, statistics
from collections import defaultdict

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "teikibin_views.csv")
MIN_DAYS = 2

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="")
    a = ap.parse_args()
    rows = [r for r in csv.DictReader(open(PATH, encoding="utf-8"))
            if r["投稿日"] >= a.since and int(r["経過日数"]) >= MIN_DAYS]
    if not rows:
        print("対象の投稿がありません"); return
    v = [int(r["閲覧数"]) for r in rows]
    print(f"対象 {len(rows)}本 (経過{MIN_DAYS}日以上)  中央値 {statistics.median(v)}  合計 {sum(v)}")
    g = defaultdict(list)
    for r in rows: g[r["分類"]].append(int(r["閲覧数"]))
    print("\n分類別 (本数 / 中央値 / 最大)")
    for k, x in sorted(g.items(), key=lambda kv: -statistics.median(kv[1])):
        print(f"  {k}: {len(x)}本 / {statistics.median(x)} / {max(x)}")
    print("\n上位3本")
    for r in sorted(rows, key=lambda r: -int(r["閲覧数"]))[:3]:
        print(f"  {r['投稿日']} {r['テーマ']}: {r['閲覧数']}")
    print("\n※1本あたり数件の差は偶然でも生じる。本数が少ない分類の中央値は参考程度に。")

if __name__ == "__main__":
    main()
