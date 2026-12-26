# 结果与结论

数据以 `results/` 下 JSON 为准。第一轮（baseline）原始观测记录于 `results/baseline_kaula_c_jal.json`：

- 暴露出多个用例的语言 API 并不对等（Jalium 用 `list`/静态 buffer，Kaula 用 `kmm_v4_alloc`），因此 baseline 排名不能直接作为编译器结论。
- 由此引出静态同构口径（`src/static/`）与扣除启动开销的净耗时口径。

后续轮次的完整数据与结论在每个提交中同步更新。
