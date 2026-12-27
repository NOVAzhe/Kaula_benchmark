# 边界情况与处理

| 边界情况 | 处理策略 | 实现位置 |
|---|---|---|
| 进程启动开销淹没短 workload | 逐次扣除同语言空程序启动耗时；对 < 5ms 的用例把循环放大 40× 再扣 | `tools/net_bench.py`, `src/amplified/` |
| 输出缓冲导致计时失真 | 被测程序在 `ready` 后显式 flush；运行器读取至 EOF | `tools/run.py` |
| stdin/stdout 管道死锁 | 先写 1 字节再 `communicate()`，限制单次超时（120s），超时 kill 并报错 | `tools/run.py:run_once` |
| 非零退出码 / 空输出 / 非整数末行 | 视为硬错误立即抛异常，绝不写进统计 | `tools/run.py:run_once` |
| 跨语言校验和不一致 / 同语言结果抖动 | 硬失败，拒绝产出结果文件 | `tools/run.py:measure` |
| 语言顺序带来的缓存/调度偏置 | 每轮正序与逆序交替 + 1 轮预热 | `tools/run.py:measure` |
| 单样本偶发尖峰 | 多轮取中位数，记录 min/max/CV，收敛门槛由 verify 校验 | `tools/run.py`, `tools/verify.py` |
| 启动扣除出现负值 | 夹紧到 0 并记录告警阈值；对短 workload 改用放大版而非依赖夹紧 | `tools/net_bench.py` |
| 编译器/工具缺失或参数非法 | 启动前显式检查并给出清晰错误，不产生半成品数据 | `tools/build.sh`, `tools/run.py` |
| 令牌与凭据泄露 | 仅通过环境变量或 GitHub Actions Secret 注入，仓库内禁止出现任何凭据 | CI 与同步流水线 |
| 套件源码/编译器缺失 | `tools/build.sh` 在编译前检查每个源码文件与编译器可执行性（兼容 PATH 命令与绝对路径），失败立即返回非 0 | `tools/build.sh` |
| 短用例 CV 偏高 | 仅凭握手总耗时不可下结论；改用放大 40× + 扣启动净耗时（Round 3） | `tools/net_bench.py`, `src/amplified/` |
| Gitee 个人空仓库无法经 API 设为公开 | Gitee API v5 对空仓库返回 `422 空仓库不支持设置为公开仓库`；先由流水线推送首个提交，再以 `PATCH /repos/{owner}/{repo}` 传 `{"name":..., "private": false}` 切公开（`public` 参数在该接口无效，`name` 必填） | `.github/workflows/sync-gitee.yml`, 交付步骤 |
| Gitee 同步目标从组织迁到个人空间 | 同步 URL 统一由 `GITEE_USER=zhe116` 拼接，README 与日志同步指向 `zhe116/Kaula_benchmark`，避免残留组织仓库链接 | `.github/workflows/sync-gitee.yml`, `README.md` |
| 跨口径归档结果的校验和误判 | 不同轮次使用过 u8/u32、动态/静态缓冲等不同数据口径，校验和只在同一 `suite`（无 suite 字段时按归档文件名）内比对；同口径内仍零容忍 | `tools/verify.py:key` |
