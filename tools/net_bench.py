#!/usr/bin/env python3
"""扣除进程启动开销后的净耗时测量。

每个被测样本紧接着跑一次同语言空程序，逐次相减后再取中位数。
握手总耗时 < 5ms 的短 workload 必须使用 --suite amplified（40× 放大版），
否则启动抖动会淹没真实计算时间；本脚本会主动提示，避免给出误导性结论。
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from run import CASES, LANGS, cv, run_once

EMPTY = {
    "c": "bin/empty/empty_c",
    "kaula": "bin/empty/empty_kaula",
    "jal": "bin/empty/empty_jal",
}


def median_diff(bin_dir, stem, v, langs, rounds, empty_dir, timeout=120.0):
    samples = {k: [] for k in langs}
    answers = {}
    for r in range(rounds + 1):
        for lang in (list(langs) if r % 2 == 0 else list(reversed(langs))):
            ans, ns = run_once(bin_dir / f"{stem}_{lang}", v, timeout)
            _, es = run_once(empty_dir / EMPTY[lang], v, timeout)
            if lang in answers and answers[lang] != ans:
                raise RuntimeError(f"{stem} v{v} {lang}: 同语言结果不稳定")
            answers[lang] = ans
            if r:
                samples[lang].append((ns - es) / 1e6)
    if len(set(answers.values())) != 1:
        raise RuntimeError(f"{stem} v{v}: 跨语言校验和不一致 {answers}")
    return answers[langs[0]], {
        k: {
            "median": round(max(0.0, statistics.median(samples[k])), 3),
            "min": round(max(0.0, min(samples[k])), 3),
            "max": round(max(0.0, max(samples[k])), 3),
            "cv_pct": round(cv(samples[k]), 3),
            "clamped": sum(1 for x in samples[k] if x < 0),
        }
        for k in langs
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin-dir", type=Path, default=Path("bin/static"))
    ap.add_argument("--empty-dir", type=Path, default=Path("bin"))
    ap.add_argument("--suite", default="static")
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--allow-short", action="store_true",
                    help="允许对短 workload 直接扣启动（仅供诊断，不用于结论）")
    args = ap.parse_args()
    if args.rounds < 1:
        ap.error("--rounds 必须 >= 1")
    langs = tuple(x.strip() for x in args.langs.split(",") if x.strip())
    if any(k not in LANGS for k in langs):
        ap.error(f"--langs 只能包含 {LANGS}")
    if args.suite != "amplified" and not args.allow_short and args.bin_dir.name == "static":
        print("提示：static 套件中 T01/T08/T09/T10 属于短 workload，"
              "其净耗时对启动噪声敏感；结论请以 amplified 套件为准。", file=sys.stderr)

    rows = []
    for stem, label in CASES:
        for v in (0, 1):
            if not all((args.bin_dir / f"{stem}_{k}").is_file() for k in langs):
                print(f"跳过 {label} v{v}（缺少对应可执行文件）", file=sys.stderr)
                continue
            ans, stats = median_diff(args.bin_dir, stem, v, langs, args.rounds, args.empty_dir)
            rec = {"case": stem, "label": label, "variant": v, "checksum": ans,
                   "suite": args.suite, "rounds": args.rounds, "stats": stats}
            for k in langs:
                rec[f"{k}_net"] = stats[k]["median"]
            rows.append(rec)
            print(f"{label:<22} v{v}  " + "  ".join(
                f"{k}={stats[k]['median']:9.2f}ms(CV {stats[k]['cv_pct']:.2f}%)" for k in langs),
                flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
    print(f"写入 {args.out}（{len(rows)} 条）")


if __name__ == "__main__":
    main()
