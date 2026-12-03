# OpenRAM 版图、远近端裕量与 Liberty 表征

本研究固定 OpenRAM 1.2.50，提交 `2f7b3866418ac1ce17ad959207a1489033d8c577`。版图以单 bank、单端口 port0、默认 RBL 控制、未开启 local array 为范围。方法建议与当前源码实现分别说明。没有执行完整宏生成、PEX、SPICE 或 STA；本轮运行的是独立源码控制流探查。

## 1. 版图布局与路径

![相对布局和远近端](results/floorplan_near_far.png)

此图依据布局坐标和布线入口绘制，不是生成的 GDS。主数据核心示意不代表可直接编译的完整 SKY130 配置。

`bank.py:206–246` 把主阵列放在右上区域，行译码/WL driver 放左侧，数据外围放下方，列译码放左下。`port_data.py:438–481` 将预充、mux、SA、WD、mask 依次向阵列外放置。SA/WD 的电气连接并联在列 mux 后的同一对线上。

`bank.py:919–973` 从左端接入 WL；`bank.py:717–744,811–839` 从下端把 BL/BR 接到数据外围。因此 WL 的近/远是左/右，BL 对 SA/WD 的近/远是下/上。右上角是长 WL 加长 BL 的候选关键点；它不一定是所有指标唯一最差位置。

四角需要分别检查：左下同时近、右上同时远、左上近 WL 远 BL、右下远 WL 近 BL。还应检查中央、子阵列边界、全部 mux way 和具有不同译码路径/供电条件的位置。实际地址对应关系应从生成网表和坐标提取，不能因镜像而假定 row0 永远是某一物理侧。

布局影响不仅是线长：SAE 是分布到每个 SA 的横向 rail（`sense_amp_array.py:180–192`），clock 是连接 DFF 的 spine/jog 网络（`sram_1bank.py:1220–1272`），供电路由存在但并不等于已经完成 IR/EM 验证。因此要在局部引脚测量 SAE、WL、BL、clock 和 VDD/VSS。

默认 RBL 列在主阵列左侧，专用 replica WL 对应结构在下方。它绕过真实行地址译码，且普通 WL 也进入 replica 列，不能把它理解成右上角真实 bit 的逐段精确复制，也不能假定只有底部一个 replica cell 对其放电有贡献。见 `port_address.py:179–218`、`replica_bitcell_array.py:219–221,293–311`、`replica_column.py:98–107`。

架构调节应按瓶颈选择：

| 选择 | 主要收益 | 同时检查的代价 |
|---|---|---|
| 增大 words_per_row | 同容量下减少行数、缩短 BL；固定字宽时 SA/WD 数量不变 | 增加列数、加长 WL、增加预充/mux规模及相应负载 |
| 增加 bank 数 | 减少单个 bank 的阵列尺度 | 控制、全局总线、面积和功耗开销 |
| 分级 global/local WL | 缩短局部 WL 驱动段 | 全局 WL、buffer 延迟、位置偏差和极性变化 |
| 增加/调节 replica 延迟 | 扩大特定读/写时序预算 | 读完成、高半周期预充/恢复以及其他控制窗口 |

SKY130 默认 Cypress 数组还要求 `(cols + sum(rbl))` 为偶数，见 `technology/sky130/custom/sky130_replica_bitcell_array.py:29`。所以 128 数据列加 1 RBL、零 spare 的逻辑示意不能直接当作这个技术分支的合法生成配置；必须把 spare/边界/strap 和对外接口一起冻结。

## 2. 如何建立远近端裕量

RBL 用于跟踪公共变化并产生控制事件；margin 是在规定工作范围及统计假设下，由局部波形验证得到的结果。不是存在 RBL 就自动获得 margin。

所有时刻从同一外部 clock 参考起算，取实际局部引脚。每个 PVT/RC、位置、数据极性、模式和失配样本分别计算，再取最差值，保留控制路径与数据路径的相关性。

### 读操作

在 SA 实际输入和本地 SAE 开启时测量有正确符号的差分：

`M_V = signed(ΔV_SA at local SAE) − ΔV_required`

`ΔV_required` 应来自该 SA 在相应 VDD、共模、输入变化速度、offset/noise 和规定再生时间下的表征。不能为所有工艺和 SA 统一指定某个固定毫伏数。

时间窗口则为：

`t_data_ready + margin_early ≤ t_SAE_local ≤ t_output_deadline − t_resolve_and_output`

其中 data_ready 是 mux 后 SA 输入达到所需差分的时刻，resolve_and_output 包括实际再生、输出级及负载。延后 SAE 可改善左边，却会吃掉右边的时间预算。两种数据极性都要测，并另行检查读扰动和半选单元数据保持。

### 写操作

有效写窗口取本地 WL 有效区间与本地 BL/BR 已满足写入电压条件区间的交集：

`T_effective = min(t_WL_off, t_BL_write_valid_end) − max(t_WL_on, t_BL_write_valid_start)`

`M_write = T_effective − T_write_required`

T_write_required 用相同波形条件下的动态写入边界确定；最终检查存储节点翻转并稳定，释放 WD 后到 WL 关闭期间没有被扰回。默认控制中 RBL 事件关闭 WD，但 WL 到下一上升沿才关闭，因此这段释放后窗口必须保留在仿真中。仅看 control 输出的 w_en 宽度不足以说明远端 bit 获得的写入窗口。

### 预充与恢复

- 测所有候选 BL 端点的共模、电平和残余差分，确认预充真正完成。
- 检查预充关闭到当地 WL 开启的非重叠裕量。
- 检查最晚 WL 关闭到下一次最早预充开启的非重叠裕量。
- 检查 SA/WD 释放、RBL 复位与下一访问的关系，覆盖首周期和 idle 恢复。

尤其检查 RBL 充高并经过延迟链使 R 下降的时刻，必须早于下一次低半周期访问开始并留出恢复裕量。若旧 R=1 保持到下一下降沿，SA 可能过早开启，写驱动也可能被 !R 抑制；只检查 SAE 不超过半周期无法覆盖这类错误。

默认 RBL delay chain 同时影响读 SA 开启、写驱动关闭和预充结束；它不是只调一个 SAE 信号。不能只通过加大 delay 来解决所有情况。

建议验证矩阵：四角、中央及结构边界 × 全部 mux way × 读0/1/写0/1 × 连续操作/读写切换/idle恢复 × 背景模式 × PVT/RC × 输入 slew/输出负载/周期/占空比。先通过筛选识别关键组合，再对候选失效进行全精度 PEX 与失配验证；不必一开始做所有因素的穷举。

核心输出应是逐位置的 margin 表，而不仅是一个访问延迟：SAE 时刻差分、SAE 早/晚裕量、有效写窗口、写后稳定性、预充恢复及非重叠裕量。原理图先定机制，PEX 测 RC 影响，再加入局部失配、供电扰动和耦合活动。

## 3. 快速且准确地产生 Liberty

流程应区分：`GDS → 提取 RC 网表 → SPICE 表征 → 组织查找表 → 写出 Liberty → 独立复核`。Liberty 的数据主要通过仿真测量获得，不是只从 GDS 直接读取。

当前源码中需要特别处理的事项：

| 项目 | 当前实现与影响 |
|---|---|
| 探针覆盖 | `lib.py:658–661` 只选 get_probe_address 与最后一个 data bit，再把该结果用于输出总线；不能证明所有位置/模式最差 |
| setup/hold 对象 | `setup_hold.py:24,55–58` 例化独立 DFF；没有完整宏的输入走线、内部 clock 分布和功能边界 |
| 跨 PVT 缓存 | `lib.py:677–685` 只在第一次创建 sh 和 times；同一 lib 对象后续 corner 复用它 |
| 输出极性 | `delay.py:1340–1346` 将 delay_hl/slew_hl 复制到 delay_lh/slew_lh；不能据此认定上升和下降都已独立测量 |
| PEX 与 trim | `sram.py:173–190` 可把 PEX 传给 lib，但 `delay.py:1160–1165` 在 trim=True 时重新生成 schematic trim；延迟激励 include 该 trim 文件 |
| 时钟脉宽 | `lib.py:544` 用 min_period/2 同时写高低最小脉宽，不等于分别扫描过 duty cycle |
| 默认 PVT | `lib.py:86–138` 默认选择 nominal 加逐轴变化，并非 process×voltage×temperature 全组合；only_use_config_corners 分支还存在 nom_corner 未赋值问题 |
| 并行 | `lib.py:153–171` 逐 corner 顺序执行；num_sim_threads 用于单个 SPICE 任务，不表示 corner 并行 |

`audit_characterizer.py` 直接执行原始方法，使用 spy/synthetic sentinel 复现了跨 corner setup/hold 复用、上升/下降复制、默认七角选择及 config-only corner 异常。结果在 `results/characterizer_audit.json`。这些是控制流检查，不是电路测量，也没有修改上游代码。

另有约束表细节：`setup_hold.py:113/131/290` 的 clock/data slew 参数使用需要审查；搜索停止条件相对于绝对目标时刻而非小的 setup/hold 数值，返回值也需核实是否为通过边界。因此最终宏边界表征应使用明确的绝对时间精度、通过侧边界和独立 clock/data slew。

建议分三层实施：

1. **架构筛选**：解析模型或 schematic、小网格、少数 PVT，快速判断 mux、分级 WL、控制延迟趋势。结果用于选择，不进入最终 release。
2. **表征主线**：冻结设计；每个需要的 RC 条件提取一次，并复用相应网表。显式列出 PVT；使用 SPICE；PEX 路线设 `trim_netlist=False` 并核对实际 include。先筛选位置和模式，再覆盖确认的最差候选；在不同 delay min/max 需求下保留相应结果，不能只取一种最大值。
3. **独立验收**：使用未用于拟合的 slew/load 中间点、其他位置和背景模式，对照 full PEX。检查延迟、slew、功耗和约束误差，再用 OpenSTA/Yosys 实际读入，检查接口、边沿、单位、条件及表格尺寸。

速度可以从以下方向提高：

- 电路/版图/PEX 与表征解耦，固定网表和模型版本并缓存已完成点；缓存键至少含网表、模型、PVT/RC、激励、slew/load、位置/模式与仿真器设置。
- 按 corner/位置或其他独立任务进行外部并行，每个 worker 使用独立进程、temp/output 和日志；限制 worker×SPICE线程数，避免核数和内存过度订阅。
- 网格先用 3×3 调试，再用 5×5 或按误差自适应加密；网格只是起点，是否足够由独立插值误差判断。
- 对边界搜索先夹住通过/失败区间，再二分；可以用相邻网格的结果热启动，但每个点需重新验证通过/失败，不能假定严格单调。
- 只有经过 full PEX 对照证明误差可控的 reduced netlist 才能用于加速；保留分布 RC、WL/BL 负载、关键耦合、RBL、控制扇出与相关供电。内点探针还需确认目标 cell 没被 trim 删除。
- 仅修正 full/trim 漏电差不能证明动态能量也恢复准确；需独立对照整个宏的读写能量、预充活动和规定背景。

准确性还依赖对外接口定义：当前默认模型是上升沿采样输入、下降沿相关读出；最终应分别表征外部 ADDR/DIN/CS/WE/WMASK 的 setup/hold、输出两极性 delay/slew、最小周期、高低脉宽和各模式功耗。测量边沿、阈值、初态、积分窗口及有效输出时刻必须统一。默认复制两种极性的问题需要先澄清实际输出波形和模型语义，不能只删掉复制语句就宣称修复。

当前阶段应把内部 margin 验证报告与 Liberty 分别验收：前者说明阵列工作裕量，后者是供数字时序/功耗工具使用的接口模型。一个能被工具读取的 .lib 文件本身不证明内部 margin 或统计良率达标。

源码审查还发现 `lib.py:568` 将网格功耗平均后写为 scalar internal_power。release 功耗模型应核实消费工具的事件能量/功率单位、漏电扣除和输出负载能量边界，再决定保留哪些依赖关系，不能把平均供电功率直接当作已经完整验证的内部能量表。
