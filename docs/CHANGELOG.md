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

## Round 3 — 同步目标改为个人 Gitee 空间

- 删除组织下的 `kaula-universe/Kaula_benchmark`；
- 在个人账号 `zhe116` 下新建 `Kaula_benchmark` 公开仓库；
- 流水线 `sync-gitee.yml` 与 README 全部改为指向 `zhe116/Kaula_benchmark`，URL 由 `GITEE_USER` 拼接，消除跨空间残留。

## Round 4 — 补齐净耗时/门禁工具与故障注入测试

- 补回 `tools/net_bench.py`（逐次扣空程序启动耗时、短 workload 提示、负夹紧计数）；
- 补回 `tools/verify.py`（校验和、CV、负夹紧、退化门禁；按 suite/归档文件隔离口径，修复跨口径误报）；
- 新增 `tests/test_runner.py`（8 项边界与故障注入单元测试）；
- 实测：8/8 单元测试通过，80 条归档结果门禁 PASS（0 告警），无任何基准源码改动。
