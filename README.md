# Kaula_benchmark

Kaula / C / Jalium 三语言同构基准测试仓库：收集全部测试代码、编译与测量方法、边界情况处理、收敛性验证与结果数据。

- GitHub: https://github.com/NOVAzhe/Kaula_benchmark
- Gitee（公开，由 GitHub 流水线同步）: https://gitee.com/kaula-universe/Kaula_benchmark

## 目录

| 路径 | 内容 |
|---|---|
| `src/baseline/` | 第一轮实现：动态分配 / `Std.Memory` 特化接口版本，10 项 × 3 语言 |
| `src/baseline/debug/` | 调试用最小样例 |
| `src/static/` | 最终主口径：全部静态全局缓冲区、三家同构 |
| `src/jal_design/` | Kaula 按 Jalium 惯用法（无结构体字面量语法、函数参数携带循环状态）重写的对照 |
| `src/amplified/` | 短 workload 放大 40 倍后的版本，用于摊薄进程启动开销 |
| `src/empty/` | 三语言空程序，用于测量启动基线 |
| `tools/` | 一键编译、严格握手计时、扣除启动时间、收敛性/回归验证 |
| `results/` | 各轮实测 JSON（含中位数、CV、校验和） |
| `docs/` | 方法论、边界情况、结果分析、变更日志 |
| `tests/` | 运行器单元测试（边界与故障注入） |

## 核心原则

1. **算法同源、API 对等**：同一递推式、同一数据宽度、同一内存布局；任何口径差异都单独记录，不混进同一张排名表。
2. **对 bug 零容忍**：逐样本校验退出码与输出；跨语言校验和必须逐位一致，不一致立即失败，不产出结果。
3. **稳定可靠交付**：每轮提交即推送 GitHub，随后由 `.github/workflows/sync-gitee.yml` 同步至 Gitee；新增或修改均同步补全文档与测试。

## 快速复现

见 `docs/METHODOLOGY.md`。最小校验：

```bash
python3 -m unittest discover -s tests -v
python3 tools/verify.py --results-only
```

## 文档

- [方法论](docs/METHODOLOGY.md)
- [边界情况与处理](docs/BOUNDARY_CASES.md)
- [结果与结论](docs/RESULTS.md)
- [变更日志](docs/CHANGELOG.md)
