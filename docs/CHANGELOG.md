# 变更日志

## Round 1 — baseline 归档与严格运行器

- 归档第一轮 10 项 × C/Kaula/Jalium 的全部源码与结果 JSON；
- 新增 `tools/run.py`：握手计时、退出码/输出/校验和严格校验、交替顺序、预热、CV 统计；
- 新增 `docs/METHODOLOGY.md`、`docs/BOUNDARY_CASES.md`、`docs/RESULTS.md`；
- 新增 GitHub → Gitee 自动同步流水线。

## Round 2 — 静态同构套件与一键构建

- 新增 `src/static/`：10 项 × 3 语言全部使用静态全局缓冲区，数据结构与宽度完全对齐；
- 新增 `tools/build.sh`：统一 C `-O3` / Kaula `-release` / Jalium `--release` 编译，预检工具链与源码完整性（已修复 PATH 命令检测）；
- `tools/run.py` 增加 `--cases` 过滤与中位数/min/max/CV 统计；
- 归档静态套件握手总耗时数据，并补全方法论与结果文档。
