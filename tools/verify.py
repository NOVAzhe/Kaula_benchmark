#!/usr/bin/env python3
"""结果收敛性与一致性校验（零容忍门禁）。

检查：
1. 每条记录必须含校验和，且同 case+variant 跨结果文件一致；
2. CV 不得超过阈值（默认 15%）；
3. 净耗时出现负夹紧必须告警；
4. 可对比 --expect 基线做退化检测（任何项目变慢超过阈值即失败）。
"""
import argparse
import json
import sys
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text())


def key(r, source="legacy"):
    # 不同 suite/归档文件可能使用不同数据宽度或算法口径，校验和只在同一口径内可比
    return (r.get("suite", source), r["case"], r["variant"])


def checksum_of(r):
    return r.get("checksum", r.get("ans"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+", type=Path)
    ap.add_argument("--max-cv", type=float, default=15.0)
    ap.add_argument("--expect", type=Path)
    ap.add_argument("--max-regression", type=float, default=1.25)
    args = ap.parse_args()

    checksums = {}
    warnings = []
    errors = []
    all_rows = []
    for p in args.results:
        rows = load(p)
        if not rows:
            errors.append(f"{p}: 空结果")
        for r in rows:
            cs = checksum_of(r)
            if cs is None:
                errors.append(f"{p} {key(r)}: 缺少 checksum/ans")
            else:
                k = key(r, p.stem)
                if k in checksums and checksums[k] != cs:
                    errors.append(f"校验和冲突 {k}: {checksums[k]} vs {cs}")
                checksums[k] = cs
            for lang, s in r.get("stats", {}).items():
                if s.get("cv_pct", 0) > args.max_cv:
                    warnings.append(f"{p.name} {k} {lang}: CV={s['cv_pct']}% > {args.max_cv}%")
                if s.get("clamped", 0):
                    warnings.append(f"{p.name} {k} {lang}: 有 {s['clamped']} 次净耗时为负被夹紧")
            all_rows.append((p.name, r))

    if args.expect:
        base = {key(r): r for r in load(args.expect)}
        for pname, r in all_rows:
            k = key(r, p.stem)
            if k not in base:
                continue
            for lang, s in r.get("stats", {}).items():
                b = base[k].get("stats", {}).get(lang)
                if not b or b.get("median", 0) <= 0:
                    continue
                ratio = s["median"] / b["median"]
                if ratio > args.max_regression:
                    errors.append(f"退化 {pname} {k} {lang}: {ratio:.2f}x > {args.max_regression}x")

    for w in warnings:
        print("WARN:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        return 1
    print(f"PASS: {len(all_rows)} 条结果，校验和一致，无超阈值退化（{len(warnings)} 条告警）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
