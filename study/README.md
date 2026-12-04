# OpenRAM 外围、阵列、控制时序与版图源码研究

研究对象：OpenRAM 1.2.50，stable 提交 `2f7b3866418ac1ce17ad959207a1489033d8c577`。

本项目从已有 6T 单元和小阵列设计经验出发，研究编译器如何把单元组织成 SRAM 宏。主例为 256 words × 32 bits、1RW、单 bank、`words_per_row=4`、`local_array_size=0`、默认 `control_logic`。讲解中的 64×128 指无 spare 的数据核心，不包含 replica、dummy、边界、strap 等物理结构。

源码位于 `../OpenRAM`。本轮已读取实际连接及布局代码，并运行独立源码方法探查；没有初始化完整 PDK、生成物理宏、执行 SPICE 或运行 DRC/LVS/PEX。控制脉冲说明来自连接与极性推导，实际宽度和裕量需要后续仿真。

进一步的布局路径、远近端裕量定义及当前 characterizer 的实现审查，见 [版图、远近端裕量与 Liberty 表征](layout_margin_lib.md)。

读写操作中的控制分发、近远端数据到达及裕量窗口，见 [时序图与读图说明](timing_diagrams.md)。图采用教学假设值，非 SPICE/PEX 波形。

## 1. 从哪一层进入

```text
sram_compiler.py
  → globals.init_openram：配置、工艺、工具初始化
  → sram_config：推导行数、列数、地址位数
  → sram：包装设计、保存交付视图
  → sram_1bank
      ├─ 地址/写数据/写掩码 DFF
      ├─ control_logic
      └─ bank
          ├─ capped_replica_bitcell_array
          ├─ port_address：行译码、WL driver、replica WL driver
          ├─ column decoder
          └─ port_data：预充、列 mux、SA、WD、写掩码逻辑
```

当前版本的 `compiler/sram.py:52` 直接选择 `sram_1bank`；`sram_1bank.py:22` 直接继承 `design, verilog, lef`。旧资料中出现的独立 `sram_base.py` 不是此 checkout 的阅读入口。`sram_1bank.py` 还存在两个 `create_modules` 定义，实际生效的是后面的第 761 行定义。

关键入口：

| 源文件 | 读什么 |
|---|---|
| `compiler/sram_config.py:108` | `recompute_sizes`，组织参数如何变成行列与地址宽度 |
| `compiler/modules/sram_1bank.py:452` | `add_modules`，顶层需要哪些模块 |
| `compiler/modules/sram_1bank.py:761` | 实际 `create_modules`，实例如何连接 |
| `compiler/modules/bank.py:159` | `create_instances`，bank 的四类主体 |
| `compiler/sram_factory.py:80` | 工艺覆盖、用户覆盖和模块缓存 |

## 2. 逻辑字如何映射到物理核心

对本例，不含 spare：

```text
物理数据列数 = word_size × words_per_row = 32 × 4 = 128
物理数据行数 = num_words / words_per_row = 256 / 4 = 64
row = A[7:2]
column_select = A[1:0]
D[i] ↔ core[row][4*i + column_select]
```

因此地址 0、1、2、3 共用第 0 条数据 WL；每组四列中的不同列属于四个逻辑字的同一数据位。地址 4 才进入下一行。读写一整个 32-bit word 时，128 条物理数据列中有 32 条通过列 mux 接到数据外围。

映射证据在 `sram_1bank.py:570/588`、`bank.py:488/525`、`column_mux_array.py:100`。Characterizer 在 `simulation.py:126/138` 也使用相同的低位选列、高位选行规则。

独立源码探查得到：

| words_per_row | 数据核心行数 | 数据核心列数 | 行地址位 | 列地址位 |
|---:|---:|---:|---:|---:|
| 1 | 256 | 32 | 8 | 0 |
| 2 | 128 | 64 | 7 | 1 |
| 4 | 64 | 128 | 6 | 2 |

默认行列估算在 `sram_config.py:77` 使用 bitcell 尺寸估算接近正方形的核心，再选择列复用比；它不是包含全部外围、时序、功耗和良率的全局优化器。做架构对照实验时应显式固定 `words_per_row`。

## 3. 外围的电气连接

```text
                            SA → dout
                             │
core BL/BR ─ column mux ─ BL_out/BR_out
     │                       │
 precharge                  WD ← din_reg
```

预充在 mux 的阵列侧；SA 输入和 WD 输出并联在 mux 后的同一对数据线上。它们在版图上上下排列，不代表数据串行穿过 SA 和 WD。

对无 spare 的 1RW 主例：

| 外围 | 规模 | 源码 |
|---|---:|---|
| 普通位线预充 | 128 对 | `port_data.py:217` |
| RBL 预充 | 1 对 | `port_data.py:303` |
| column mux | 128 个双线 pass 单元，形成 32 组 4:1 | `column_mux_array.py:100` |
| Sense amplifier | 32 个 | `port_data.py:227` |
| Write driver | 32 个 | `port_data.py:248` |
| 列选择 | 4 根 one-hot 线 | `bank.py:525` |
| 行译码/WL driver | 64 行 | `port_address.py:159` |

SA 与 WD 连接见 `port_data.py:352/380`。replica WL 由单独的 driver 根据 `wl_en` 产生，不是普通行译码器的第 65 个地址输出，见 `port_address.py:179/205`。同行未选列仍受到 WL 激活影响，后续半选验证应按这种真实连接建立。

## 4. 默认控制时序

先读 `control_logic_base.py` 和 `control_logic.py` 的 `connect_inst`，再读说明文档。部分旧注释和简化文档与当前连接不同。

令 `cs=!csb_reg`、`we=!web_reg`、`we_bar=web_reg`，忽略门传播延迟后，1RW 默认控制近似为：

```text
C = cs & clk_buf
B = cs & !clk_buf
R = delayed(!rbl_bl)           # 奇数级反相延迟链

wl_en    = BUF(B)
p_en_bar = BUF(!(C & R))       # 低有效
s_en     = R & B & we_bar
w_en     = we & !R & B
```

`clk_buf` 是同相时钟缓冲。控制、地址、写数据和写掩码由上升沿 DFF 采样，见 `control_logic_base.py:319` 及 `sram_1bank.py:570/588/606/628`。

对已进入正常连续访问、上周期 RBL 已放电的情况：

| 事件 | 控制行为 |
|---|---|
| 上升沿 | 锁存输入；B 下降，WL、SA 关闭；C 上升且旧 R=1，低有效预充开始 |
| 高半周期内 | RBL 充高，再经延迟链使 R 下降，预充脉冲结束；译码与写数据准备 |
| 下降沿 | B 上升，选中 WL 和 replica WL 开启；普通 BL 发展差分，RBL 开始放电；写操作打开 WD |
| RBL 放电事件经延迟链到达 | R 上升；读操作打开 SA，写操作关闭 WD |
| 下一上升沿 | WL 和 SA 关闭，进入下一周期 |

关键连接：`control_logic.py:194/216/235/270/325`；C/B 在 `control_logic_base.py:243/290`。

三个容易误解的结论：

- 默认预充是受 RBL 反馈影响的脉冲，不能直接画成整个高半周期持续有效。
- RBL 控制 SA 开启和 WD 关闭；实际 WL 关闭仍跟随下一次上升沿，不能说它被 RBL 自动关断。
- RBL 是复制路径，不是被选中真实 bit 的完成握手；RBL WL 在写时也会运行。

第一周期、长时间 idle 后恢复、极端占空比以及未充分预充均需单独仿真；上述正常周期推导不能替代这些启动条件验证。

另有 `control_logic_delay` 可选路径，它关闭 RBL 并采用多抽头延迟链。`options.py:84` 给出默认 taps `[2,10,11,17,31]`，`control_logic_delay.py:103` 的自动计算流程标明未完成且未调用。其门连接也改变了 WL/写入窗口，不能把默认 RBL 时序图原样套用，更不能把 tap 数当作固定时间。

行为模型在 `compiler/base/verilog.py:149/217/252` 描述上升沿锁存、下降沿执行读写。文件第 85 行附近明确把 `DELAY` 和 `T_HOLD` 作为任意行为参数。它可以检查接口协议，但不能证明预充宽度、感放时序、写脉宽和失配裕量。

## 5. 版图如何组织

OpenRAM 在同一层次对象中维护网表与几何结构。基础单元可以从技术库的 `sp_lib` 和 `gds_lib` 加载；参数化模块再按专用结构完成拼接、放置和布线。

`factory.create` 的选择顺序是显式用户覆盖、工艺覆盖、默认配置类；同类同参数模块复用对象，不同几何参数生成不同名字。读代码时必须确认最终选中哪个类。

对默认单端口 port0，`bank.py:206` 的坐标关系为：

```text
                   数据阵列 / replica / 边界
 row decoder       数据阵列 / replica / 边界
 + WL drivers      数据阵列 / replica / 边界
                   precharge
 column decoder    column mux
                   sense amps
                   write drivers
                   write-mask logic
```

这是相对布局示意，不是生成 GDS 的截图，也不按比例。控制器和输入 DFF 由外层 `sram_1bank` 放置；control 在 bank 左侧，行地址 DFF 位于相应上侧，数据/列地址/掩码 DFF 沿下侧通道排列。`sram_1bank.py:787` 先估计通道，试算连接所需空间，再重新放 DFF。

外围对齐的关键在 `bank.py:198`：从实际阵列取得数据列 x offsets，再传给 `port_data`。预充按每列对齐，SA/WD 每隔 `words_per_row` 个数据列取一个位置。因此含 strap 或局部阵列间隙时，也不应自行用理想 bitcell width 代替实际 offsets。

`create_layout` 通常执行放置、按信号类别布线、坐标归一化、边界及受选项控制的 DRC/LVS。专用路由包括 BL、WL、RBL、列选择、控制和电源，也会使用 channel/supply router；其主体是 SRAM 专用生成器。

阵列层级进一步包装为：

```text
capped_replica_bitcell_array
  → replica_bitcell_array
      → 主 bitcell_array
      → replica columns / replica WL 对应结构 / dummy structures
  → 外围 row/column caps 或 dummy arrays
```

`local_array_size=0` 采用以上路径；大于 0 时切换到 `global_bitcell_array → 多个 local_bitcell_array`，加入本地 WL buffer 和全局 WL。该选项会改变驱动规模及部分极性，不只是把布局切块，见 `bank.py:375`、`local_bitcell_array.py:78`、`wordline_driver.py:47`。

## 6. SKY130 的实际分支

`technology/sky130/tech/tech.py:17` 默认选择 `tech_cypress_cell`；它在 `tech_configs/tech_cypress_cell.py:36` 将单端口 bitcell、replica、dummy、数组及边界类替换为 `sky130_*` 实现。

`sky130_bitcell_array.py:28/48` 组合 opt1/opt1a、镜像和 wlstrap pattern。工艺还规定 endcaps、corners、引脚映射和层信息。因此不能把通用 bitcell_array 的理想网格当成默认 SKY130 的全部物理结构。

默认 Cypress 路径还在 `sky130_replica_bitcell_array.py:29` 要求数据列加 RBL 列数为偶数。本笔记无 spare 的 64×128 用于解释逻辑核心；128列加1条RBL、零spare不满足该条件，不能直接当作此技术分支已验证的可编译配置。

特别注意：`macros/sram_configs/sky130_sram_1rw_tiny.py:29` 显式使用 `tech_custom_cell`，与默认技术分支不同。比较宏时必须同时记录 `tech_file`、端口配置、spares、`local_array_size`、控制器和列复用。

官方 1 KiB 示例启用了一个 spare row 和 spare column。直接调用当前 `recompute_sizes` 及 Verilog writer 可观察到，本研究的 mux4 主例加入同样 spares 后，行数由 64 变 65、行地址由 6 位变 7 位、总地址由 8 位变 9 位、数据由 32 位变 33 位。顶层还暴露 `spare_wen`。该结构不等于保持接口不变的透明 BISR，后续必须定义合法地址、spare 访问和外部 remap 协议。

## 7. 已运行的源码探查

运行：

```powershell
uv run --no-project python study/probe_source.py
```

脚本用 Python AST 载入原始类，跳过依赖 EDA 的导入与初始化，只执行实际 `recompute_sizes`、地址映射方法和 Verilog writer。所有类方法保留上游原始实现；提供的是最小非 EDA 参数对象。

已检查 mux1、mux2、mux4、mux4+spares 四种情况，每种枚举 256 个逻辑地址和 32 个数据位，共 32,768 个映射，检查越界及重叠，并输出四份行为模型。这个结果证明这些源码方法的组织关系，不能当成宏生成或电路验证结果。

输出文件：

- `results/source_probe.json`：版本、组织参数、源码 SHA256 和方法行号索引。
- `results/mux4_address_map.csv`：8,192 个逻辑 bit 到数据核心坐标的映射。
- `results/study_256x32_*.v`：调用上游 writer 输出的接口行为模型，没有运行 HDL 仿真。

## 8. 接下来的三个实验

1. 固定一种技术分支，比较 mux1/2/4：记录实际层次、引脚、外框、数据列 offsets、SA/WD 数量及 BL/WL 长度；检查 spare 对接口的影响。先得到网表和布局事实，再比较 PPA。
2. 对默认控制记录外部 clk、clk_buf、cs、we、WL/RWL、BL/BR、RBL、R、p_en_bar、w_en、s_en、dout。覆盖连续读写、读写切换、idle 恢复、首周期、远近端和占空比，测 SAE 时刻真实 BL 差分与有效写脉宽。
3. 比较默认 RBL 与 delay 变体，再加入 PVT/PEX：记录访问延迟、读写成功窗口、能量、预充恢复和控制失效。固定 taps 不应沿用其他组织的标定结果。

Characterizer 的 `delay.py:176` 测外部 clk FALL 到 SAE RISE；`delay.py:871` 检查 SAE 延迟不超过半周期。这项检查不等于 SAE 时刻的输入差分、offset 或统计裕量签核。源码中的某些位线快照测量也不在 SAE 开启瞬间，实验时应自行明确探针和测量时刻。

首次源码研究时（2026-12-03），本机 Windows 环境未发现 ngspice、Magic、Netgen 可执行文件，WSL 未安装发行版；该次研究没有改变系统环境。下一步电路与版图实验需要先建立固定版本的 Linux/WSL2 或容器工具环境及完整 PDK。
