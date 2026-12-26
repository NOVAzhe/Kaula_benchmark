#!/usr/bin/env python3
"""严格握手计时基准运行器（C / Kaula / Jalium）。

设计要点（对 bug 零容忍）：
1. 每次运行前立即写入单字符档位 v，避免进程启动等待 stdin 造成的计时污染；
2. 每个样本都校验退出码、stdout 非空、末行可解析为整数；
3. 所有语言、所有轮次的计算结果必须完全一致（不一致立即抛错，拒绝产出结果）；
4. 预热 1 轮不计入统计；正式轮次按正序/逆序交替，抵消缓存与调度偏置；
5. 输出中位数、最小值、最大值、变异系数 CV，供收敛性判定。

用法：
  python3 tools/run.py --bin-dir bin/baseline --suite baseline --rounds 5 --out results/x.json
"""
import argparse
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

CASES = [
    ("T01_prime", "素数统计"),
    ("T02_bitops", "整数位运算"),
    ("T03_float", "浮点计算"),
    ("T04_seq_read", "连续内存读取"),
    ("T05_seq_write", "连续内存写入"),
    ("T06_rand_indep", "独立随机读取 (1 GiB)"),
    ("T07_rand_dep", "依赖随机读取 (1 GiB)"),
    ("T08_obj_alloc", "普通对象分配"),
    ("T09_big_reuse", "大块内存复用"),
    ("T10_arena", "Arena 内存分配"),
]
LANGS = ("c", "kaula", "jal")
VARIANTS = (0, 1)
DEFAULT_TIMEOUT = 120.0


def run_once(path, v, timeout=DEFAULT_TIMEOUT):
    """返回 (checksum:int, elapsed_ns:int)。任何异常都不会被吞掉。"""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"缺少可执行文件: {p}")
    if v not in VARIANTS:
        raise ValueError(f"非法档位 v={v}，仅允许 {VARIANTS}")
    t0 = time.perf_counter_ns()
    proc = subprocess.Popen(
        [str(p), str(v)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        proc.stdin.write(bytes([48 + v]))
        proc.stdin.flush()
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise RuntimeError(f"{p.name} v{v} 超时（>{timeout}s）") from None
    elapsed = time.perf_counter_ns() - t0
    if proc.returncode != 0:
        raise RuntimeError(
            f"{p.name} v{v} 退出码 {proc.returncode}: {err[:400]!r}"
        )
    lines = [x.strip() for x in out.splitlines() if x.strip()]
    if not lines:
        raise RuntimeError(f"{p.name} v{v} 无输出（stdout 为空）")
    try:
        ans = int(lines[-1])
    except ValueError:
        raise RuntimeError(
            f"{p.name} v{v} 末行非整数: {lines[-1]!r}"
        ) from None
    return ans, elapsed


def cv(samples):
    """样本变异系数（%）；样本数 < 2 返回 0。"""
    if len(samples) < 2:
        return 0.0
    mean = statistics.mean(samples)
    if mean <= 0:
        return 0.0
    return statistics.pstdev(samples) / mean * 100.0


def measure(bin_dir, stem, v, langs, rounds, timeout=DEFAULT_TIMEOUT):
    samples = {k: [] for k in langs}
    answers = {}
    for r in range(rounds + 1):
        order = list(langs) if r % 2 == 0 else list(reversed(langs))
        for lang in order:
            path = bin_dir / f"{stem}_{lang}"
            ans, ns = run_once(path, v, timeout)
            if lang in answers and answers[lang] != ans:
                raise RuntimeError(f"{stem} v{v} {lang}: 结果不稳定 {answers[lang]} != {ans}")
            answers[lang] = ans
            if r:
                samples[lang].append(ns / 1e6)
    if len(set(answers.values())) != 1:
        raise RuntimeError(f"{stem} v{v}: 跨语言校验和不一致 {answers}")
    stats = {
        k: {
            "median": round(statistics.median(samples[k]), 3),
            "min": round(min(samples[k]), 3),
            "max": round(max(samples[k]), 3),
            "cv_pct": round(cv(samples[k]), 3),
        }
        for k in langs
    }
    return answers[langs[0]], stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin-dir", required=True, type=Path)
    ap.add_argument("--suite", default="baseline")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    ap.add_argument("--cases", default="", help="逗号分隔的用例 stem，默认全部")
    args = ap.parse_args()
    if args.rounds < 1:
        ap.error("--rounds 必须 >= 1")
    langs = tuple(x.strip() for x in args.langs.split(",") if x.strip())
    if not langs or any(x not in LANGS for x in langs):
        ap.error(f"--langs 只能包含 {LANGS}")
    if not args.bin_dir.is_dir():
        ap.error(f"--bin-dir 不存在: {args.bin_dir}")

    selected = [x.strip() for x in args.cases.split(",") if x.strip()] if args.cases else None
    if selected and any(x not in dict(CASES) for x in selected):
        ap.error(f"--cases 含未知用例: {selected}")
    rows = []
    for stem, label in CASES:
        if selected is not None and stem not in selected:
            continue
        for v in VARIANTS:
            ans, stats = measure(args.bin_dir, stem, v, langs, args.rounds, args.timeout)
            rec = {
                "case": stem,
                "label": label,
                "variant": v,
                "checksum": ans,
                "suite": args.suite,
                "rounds": args.rounds,
                "stats": stats,
            }
            for k in langs:
                rec[f"{k}_ms"] = stats[k]["median"]
                rec[f"{k}_cv_pct"] = stats[k]["cv_pct"]
            if "c" in stats and "kaula" in stats:
                rec["c_over_kaula"] = round(stats["c"]["median"] / stats["kaula"]["median"], 4)
            if "kaula" in stats and "jal" in stats:
                rec["kaula_over_jal"] = round(stats["kaula"]["median"] / stats["jal"]["median"], 4)
            rows.append(rec)
            line = f"{label:<22} v{v}  " + "  ".join(
                f"{k}={stats[k]['median']:9.2f}ms(CV {stats[k]['cv_pct']:.2f}%)" for k in langs
            )
            print(line, flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
    print(f"写入 {args.out}（{len(rows)} 条，全部校验和一致）")


if __name__ == "__main__":
    main()
