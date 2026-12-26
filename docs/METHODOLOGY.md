# 基准方法论

## 1. 测试对象

| 语言 | 编译器 / 参数 |
|---|---|
| C | `gcc -O3`（参照基线） |
| Kaula | `kaulac -release -cc gcc -output-format elf`（第一轮曾用 `-opt O3`，与 `-release` 实测等价） |
| Jalium | `jal build <file> -o <out> --release` |

## 2. 握手计时协议

每个被测程序按固定协议运行：

1. 打印 `ready` 并 `fflush(stdout)`；
2. 阻塞等待 stdin 的一个字节 `v`（ASCII `0` 或 `1`，分别对应小/大档位）；
3. 收到字节后**立即**开始被测计算，结束时在最后一行输出整数校验和并退出。

运行器在写入该字节的同一时刻开始计时，到进程退出为止。这样进程加载、动态链接、全局初始化都发生在计时开始之前；但**从进程 spawn 到写入字节之前**的时间仍会计入，因此：

- 净耗时 = 单次总耗时 − 同语言空程序单次耗时（逐次配对相减后再取中位数，见 `tools/net_bench.py`）；
- 短 workload（< 5 ms）必须放大 40 倍（`src/amplified/`）再扣启动，避免被启动噪声淹没。

## 3. 防作弊与正确性约束

- 三语言同一用例、同一档位的最终校验和必须完全相等，任何不等立即 `RuntimeError`，拒绝写入结果文件；
- 每轮预热 1 次不计入统计；正式轮次语言顺序正序/逆序交替；
- 统计中位数、最小值、最大值与变异系数 CV；校验收敛（见 `tools/verify.py`）。

## 4. 版本口径

| 轮次 | 口径 | 用途 |
|---|---|---|
| baseline | 最早实现（动态 `kmm_v4_alloc` / `Std.Memory` / `list` 混用） | 记录发现 API 不对等问题 |
| static | 全部改为静态全局缓冲区，三家同构 | 最终主排名口径 |
| jal_design | Kaula 按 Jalium 语法习惯重写 | 排除语言惯用法差异 |
| amplified | 短 workload 40× 放大 | 扣除启动后的可信净耗时 |

## 5. 静态同构主口径（`src/static/`）

第一轮发现 API 不对等后，将所有内存用例统一为三家等价的**静态全局缓冲区**：

- C：`static unsigned int buf[N]`；
- Kaula：`u32 buf[N]`；
- Jalium：`buffer buf[N]:u32`（record 数组同理）。

编译参数统一为 C `-O3`、Kaula `-release`、Jalium `--release`。由 `tools/build.sh static` 一键重建，由 `tools/run.py` 严格计时。
对应数据：`results/static_handshake.json`（握手总耗时）。
