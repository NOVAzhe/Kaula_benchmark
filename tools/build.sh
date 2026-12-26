#!/usr/bin/env bash
# 严格编译指定套件的全部用例：C(-O3) / Kaula(-release) / Jalium(--release)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SUITE="${1:-static}"
SRC="$ROOT/src/$SUITE"
OUT="$ROOT/bin/$SUITE"
KAULAC="${KAULAC:-/tmp/kaula/build/bin/kaulac}"
JAL="${JAL:-/tmp/jalium/jal}"
CC="${CC:-gcc}"

if [ ! -d "$SRC" ]; then echo "错误：套件源码目录不存在 $SRC" >&2; exit 2; fi
for tool in "$CC" "$KAULAC" "$JAL"; do
  if [[ "$tool" == */* ]]; then
    if [ ! -x "$tool" ]; then echo "错误：编译器不可执行 $tool（可用 CC/KAULAC/JAL 环境变量覆盖）" >&2; exit 2; fi
  else
    if ! command -v "$tool" >/dev/null 2>&1; then echo "错误：PATH 中找不到编译器 $tool" >&2; exit 2; fi
  fi
done

mkdir -p "$OUT"
shopt -s nullglob
stems=()
for f in "$SRC"/T*.c; do stems+=("$(basename "$f" .c)"); done
if [ "${#stems[@]}" -eq 0 ]; then echo "错误：$SRC 下没有 T*.c 用例" >&2; exit 2; fi

TMPDIR_BUILD="$(mktemp -d)"
trap 'rm -rf "$TMPDIR_BUILD"' EXIT

for stem in "${stems[@]}"; do
  for ext in c kl jal; do
    if [ ! -f "$SRC/$stem.$ext" ]; then echo "错误：缺少 $SRC/$stem.$ext" >&2; exit 2; fi
  done
  echo "[build] $stem"
  "$CC" -O3 -o "$OUT/${stem}_c" "$SRC/$stem.c"
  "$KAULAC" -release -cc "$CC" -output-format elf -output-dir "$TMPDIR_BUILD" "$SRC/$stem.kl" >/dev/null
  if [ ! -x "$TMPDIR_BUILD/$stem" ]; then echo "错误：kaulac 未产出 $TMPDIR_BUILD/$stem" >&2; exit 2; fi
  cp "$TMPDIR_BUILD/$stem" "$OUT/${stem}_kaula"
  "$JAL" build "$SRC/$stem.jal" -o "$OUT/${stem}_jal" --release >/dev/null
done
echo "完成：$OUT（${#stems[@]} 项 × 3 语言）"
