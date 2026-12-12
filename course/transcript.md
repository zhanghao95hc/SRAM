# SRAM 设计与验证 · 中英对照讲义

时间为完整视频中的位置，包含片头。点击离线目录中的句子可从对应位置播放。

第 8 至 10 章的时间 u 是无量纲教学假设。第 11 章的电路数据来自 FreePDK45 单元级仿真。


## 00:00:00   01  从一次错读理解静态存储器

From a read error to an SRAM specification


### 00:00:03   01.01   为什么只有一个角落读错

**读成功 = 判对数据 + 按时送达**


**00:00:03** 假设你做了一块静态随机存取存储器，只有右上角的几个地址偶尔读错。<br>
Imagine an SRAM that occasionally misreads just a few addresses in the upper right corner.


**00:00:08** 把同一份数据写到左下角，控制器给出一样的读命令，每次却都读对。<br>
Write the same data in the lower left. The same read command works every time.


**00:00:14** 一个直觉是右上角的单元特别弱，可是还有另一种解释。<br>
Weak cells in that corner are one possibility. But there is another explanation.


**00:00:19** 字线到得晚，位线上的电压差还没拉开，灵敏放大器就开始判决了。<br>
The wordline may arrive late, so sensing starts before enough bitline differential develops.


**00:00:25** 即使放大器判对了，数据送到输出引脚太迟，外部也会采错。<br>
Even a correct decision can be sampled incorrectly if it reaches the output pin too late.


**00:00:30** 这门课用一块小存储器串起单元、外围、控制和版图，逐层追查这些问题。<br>
We will trace such faults through the cells, periphery, control and layout of a small memory.


**00:00:36** 再把波形变成时序库，讨论怎样验证、估计良率，最后交付给芯片团队。<br>
We will turn waveforms into timing libraries, then cover verification, yield estimation and release.


### 00:00:43   01.02   静态、随机和易失各指什么

**“静态”指通电保持，无需周期刷新**


**00:00:43** 高速缓存、处理器旁边的暂存区和片上队列，都常用静态存储器。<br>
Caches, processor scratchpads and on-chip queues often use SRAM.


**00:00:49** 这里的静态，是说供电正常且干扰足够小时，反馈电路能一直维持信息。<br>
Static means feedback maintains the bit while power is valid and disturbances stay small.


**00:00:55** 典型的动态存储单元靠电容上的电荷记忆，电荷会漏走，所以需要定期刷新。<br>
A typical DRAM bit stores charge on a capacitor. Leakage makes periodic refresh necessary.


**00:01:02** 静态单元免去了刷新，仍然会漏电，彻底掉电以后也不能保证原来的状态。<br>
SRAM needs no refresh, but it still leaks current and cannot guarantee retention after power loss.


**00:01:08** 静态触发器也能保存一位，不过大阵列能让很多单元共用读写电路。<br>
A static flip-flop also stores one bit. Large arrays share access circuits across many cells.


**00:01:13** 随机存取表示可以直接给出目标地址，不用依次读完前面的内容。<br>
Random access lets you supply an address directly without reading all preceding entries.


**00:01:18** 地址可以任意选，内部的信号却要沿着金属线传播，各处延迟仍然有差别。<br>
Addresses are freely selectable, yet propagation along metal wires still varies by location.


### 00:01:25   01.03   把一千零二十四字节拆成行和列

**256 × 32 bit = 8,192 bit = 1 KiB**


**00:01:25** 设定一个具体规格，存储器有二百五十六个字，每个字三十二位。<br>
Our example stores 256 words of 32 bits each.


**00:01:30** 两项相乘是八千一百九十二个数据位，每八位一字节，容量正好一千零二十四字节。<br>
That is 8,192 data bits, or exactly 1,024 bytes at eight bits per byte.


**00:01:37** 这个宏的地址按字编号，从零到二百五十五，所以地址引脚需要八根。<br>
Word addresses run from 0 to 255, requiring eight address pins.


**00:01:43** 如果处理器按字节编址，对齐访问时，最低两位表示字内的字节位置。<br>
On a byte-addressed processor, the two low bits specify the byte offset in an aligned word.


**00:01:48** 接到存储器前，还要扣除基地址，再把字节偏移换成对应的字地址。<br>
Subtract the base address and convert the byte offset into a word address before accessing the macro.


**00:01:54** 现在把四个字放在同一物理行里，二百五十六个字只需要六十四行。<br>
With four words per physical row, 256 words occupy just 64 rows.


**00:01:59** 一行容纳一百二十八个数据位，外围再选出其中三十二位送往输出。<br>
Each row holds 128 data bits. The periphery selects 32 of them for output.


**00:02:05** 这里算的是有效数据，实际版图还要给复制列、边界单元和外围腾出位置。<br>
This counts payload only. Replica columns, edge cells and peripheral circuits also need layout space.


### 00:02:11   01.04   一次同步访问有哪些约定

**csb = 0  ·  web = 1  →  READ**


**00:02:11** 接下来按照仓库里生成的单端口行为模型，读一遍外部时序。<br>
Let us read the interface timing in the single-port behavioral model generated in this repository.


**00:02:16** 单端口的意思是，同一个访问机会只能发出一个读请求或者一个写请求。<br>
One access slot on this port accepts either a read request or a write request.


**00:02:22** 片选拉低才允许访问，此时写控制为低表示写入，为高表示读取。<br>
Chip select must be low. With the chip selected, write control low means write and high means read.


**00:02:28** 在时钟上升沿，模型把地址、控制、输入数据和写掩码一起采样。<br>
At the rising clock edge, the model samples the address, controls, input data and write mask.


**00:02:33** 真实电路还要在采样沿前后留出建立和保持时间，避免寄存器采错。<br>
Real registers also need setup and hold time around the sampling edge for reliable capture.


**00:02:39** 到了下降沿，模型按刚才采到的请求更新存储内容，或安排读数据输出。<br>
On the falling edge, the captured request updates memory or schedules a read output.


**00:02:45** 模型中有意留了一段输出未知的区间，验证时要选准比较数据的时刻。<br>
The model deliberately marks the output unknown for a while. Choose the comparison time carefully.


**00:02:51** 代码里写死的延迟用于行为演示，实际引脚时序还得靠电路表征来确定。<br>
Fixed model delays illustrate behavior. Circuit characterization must establish actual pin timing.


### 00:02:57   01.05   用一次局部写检查掩码方向

**wmask[3:0] = 0101**


**00:02:57** 三十二位数据分成四个字节，每个字节由一位写掩码单独控制。<br>
The 32 data bits form four bytes, each controlled by its own write-mask bit.


**00:03:02** 表中每两个十六进制字符代表一个字节，最高字节排在最上面。<br>
Each pair of hexadecimal digits denotes a byte. The most significant byte appears first.


**00:03:07** 先完整写入一组旧数据，再送入四个全都不同的新字节，方便发现接线错误。<br>
Write the old word first, then present four distinct new bytes so wiring errors stand out.


**00:03:14** 掩码从高到低依次为零、一、零、一，模型规定一表示允许更新。<br>
From high to low, the mask is zero, one, zero, one. A one enables an update in this model.


**00:03:19** 从编号零开始数，最低字节和第二号字节被改写，另外两个保留原值。<br>
Counting from zero, bytes zero and two change. The other two keep their old values.


**00:03:25** 读回时要比较全部四个字节，只看被改写的两组，会漏掉意外覆盖。<br>
Compare all four bytes on readback. Checking only the two enabled lanes misses unintended writes.


**00:03:31** 还可以用全零掩码再写一次，确认即使输入翻转，存储内容也保持不变。<br>
Repeat with an all-zero mask to check that changes on the input leave memory intact.


### 00:03:37   01.06   练习：把第七十五号字定位到单元

**75 = 18 × 4 + 3  ·  4 × 5 + 3 = 23**


**00:03:37** 现在暂停想一想，字地址是七十五，数据位编号是五，该去阵列哪里找？<br>
Pause here. For word address 75 and data bit index 5, where is the corresponding cell?


**00:03:43** 沿用每行四个字的安排，所有编号都从零开始，列按位交错排放。<br>
Keep four words per row, use zero-based indices and interleave columns by bit position.


**00:03:48** 七十五除以四，商十八，余三，所以行译码器选中编号十八的字线。<br>
Dividing 75 by four gives 18 with remainder three. The row decoder selects wordline 18.


**00:03:54** 余数三控制列选择，在每组四根数据列里，都取最后一根。<br>
Remainder three selects the last column in each group of four.


**00:03:59** 数据位五对应的列组从二十开始，再加上三，得到核心数据列二十三。<br>
Bit five belongs to the group starting at column 20. Adding three gives data column 23.


**00:04:05** 反向验证时，把列号除以四取余，再加上行号乘四，就能还原地址七十五。<br>
To check, add the column remainder modulo four to four times the row index. That gives address 75.


**00:04:11** 拿到这对坐标，我们可以追进一个单元，看看它怎样保存和交出这一位。<br>
With these coordinates we can enter a single cell and see how it holds and delivers that bit.


## 00:04:18   02  六个晶体管怎样保存一位

How six transistors store one bit


### 00:04:21   02.01   先从两只反相器看反馈

**Q = NOT(QB)  ·  QB = NOT(Q)**


**00:04:21** 先看六管单元中间的四个管子，左右各两个，组成两只互相驱动的反相器。<br>
Four central devices form two inverters, one on each side, each driving the other.


**00:04:27** 每只反相器上面是接电源的上拉管，下面是接地的下拉管。<br>
Each inverter has a pull-up to the supply and a pull-down to ground.


**00:04:32** 输入为高时，下拉管导通，输出接近地电位，输入为低时正好相反。<br>
A high input turns on the pull-down and brings the output near ground. A low input does the reverse.


**00:04:38** 假设左边存零，左节点的低电压送到右边，就会让右节点保持高电平。<br>
Suppose the left node holds zero. Its low voltage keeps the right inverter output high.


**00:04:44** 右边的高电压又送回左边，继续打开左侧下拉管，把零稳稳地拉住。<br>
The high right node feeds back to keep the left pull-down on and reinforce the zero.


**00:04:49** 把两个节点的高低互换，这个推理依然成立，所以同一结构有两个稳定状态。<br>
Swap the two node levels and the argument still works. The circuit has two stable states.


**00:04:56** 在两个状态之间还有不稳定的平衡点，微小的不对称就可能决定最终走向。<br>
An unstable equilibrium lies between them. A tiny imbalance can determine where the cell settles.


**00:05:02** 因此没有预置机制的存储器刚上电时，不能默认每一位都等于零。<br>
At power-up, memory without initialization circuitry cannot be assumed to contain all zeros.


### 00:05:07   02.02   字线怎样把单元接到位线

**WL ↑   →   BL ↔ Q   ·   BR ↔ QB**


**00:05:07** 剩下两只访问管像受控开关，分别把左右存储节点接到一对位线上。<br>
Two access devices act as controlled switches linking the storage nodes to the bitline pair.


**00:05:13** 同一行的访问管由同一根字线控制，同一列的许多单元则共用位线。<br>
Cells in a row share wordline control. Cells in a column share bitlines.


**00:05:18** 字线拉低时，访问管关断，别的行可以使用这对位线，当前单元继续保持。<br>
With its wordline low, a cell holds its state while other rows use the bitline pair.


**00:05:24** 准备读出时，先把两根位线都充到接近电源电压，再让它们彼此均衡。<br>
Before a read, precharge both bitlines near the supply and equalize them.


**00:05:30** 均衡能减小上一次访问留下的差分，否则新数据先要抵消旧的偏差。<br>
Equalization reduces residual differential that a new read would otherwise have to overcome.


**00:05:35** 解除预充和均衡以后，再打开目标字线，让单元决定哪一边的电压先下降。<br>
Release precharge and equalization, then raise the selected wordline so the cell can develop a signal.


**00:05:42** 若预充管一直强力供电，单元就得和它争电流，差分建立也会受影响。<br>
If a strong precharger stays on, it fights the cell current and affects differential development.


### 00:05:48   02.03   读零时为什么零节点反而升高

**VQ ≈ VBL × Rpd / (Racc + Rpd)**


**00:05:48** 仍然让左边存零，右边存一，现在从已经预充的左位线沿电流方向往下走。<br>
Keep zero on the left and one on the right. Follow current from the precharged left bitline.


**00:05:54** 电流先经过左侧访问管，再经过左侧下拉管流到地，左位线逐渐放电。<br>
Current flows through the left access transistor and pull-down to ground, discharging the left bitline.


**00:06:00** 两只管子的连接点恰好是存零的节点，下拉管有电阻，这里就会出现压降。<br>
Their junction is the stored zero. The pull-down has finite resistance, so a voltage develops there.


**00:06:06** 暂时把两只管子看成串联电阻，节点电压约等于位线电压乘以下拉电阻占比。<br>
As a rough divider, the node voltage is the bitline voltage times the pull-down share of resistance.


**00:06:12** 假设访问电阻是下拉电阻的三倍，节点会抬到当时位线电压的四分之一。<br>
If access resistance is three times pull-down resistance, the node reaches a quarter of the bitline voltage.


**00:06:18** 抬升太高会让右节点下滑，又削弱左边的下拉，这个反馈可能把单元翻转。<br>
Too much rise pulls the right node down, weakening the left pull-down. Feedback can flip the bit.


**00:06:24** 真实晶体管的电流随偏置改变，手算只看趋势，翻不翻要看两侧的动态轨迹。<br>
Device currents change with bias. The divider shows a trend. Both node trajectories determine an upset.


### 00:06:31   02.04   估算一个小差分要等多久

**Δt ≈ CBL × ΔV / Iread = 250 ps**


**00:06:31** 图中只画读出初期，右位线接近原来的高电平，左位线慢慢下降。<br>
In this sketch of early readout, the right bitline stays near its initial high while the left one falls.


**00:06:36** 位线越长，连接的单元越多，金属和晶体管贡献的总电容往往也越大。<br>
Longer bitlines usually connect more cells, adding metal and transistor capacitance.


**00:06:42** 用一组假设值做估算，左位线电容一百飞法，平均净放电电流二十微安。<br>
For an estimate, assume 100 femtofarads on the left bitline and 20 microamps of average net discharge.


**00:06:48** 若另一侧保持不变，要建立五十毫伏的差分，左边必须移走多少电荷？<br>
If the other side stays fixed, how much charge must leave the left bitline to develop 50 millivolts?


**00:06:54** 电容乘以电压变化量，得到五飞库仑，再除以电流，得到二百五十皮秒。<br>
Capacitance times voltage change gives five femtocoulombs. Dividing by current gives 250 picoseconds.


**00:07:00** 保持其他条件不变，把电容减半，这段等待时间也会近似减半。<br>
With all other conditions fixed, halving the capacitance roughly halves this interval.


**00:07:05** 这个估算只覆盖位线放电，还没有算译码、字线传播、列选择和放大器再生。<br>
This covers bitline discharge only. Decoding, wordline propagation, column selection and sensing add delay.


**00:07:12** 设计时还要回到放大器输入端，确认传过去的差分确实够它分辨。<br>
At design time, check that the differential reaching the sense amplifier input is actually sufficient.


### 00:07:17   02.05   写零和写一怎样打破原有状态

**写 0   ·   BL = 0   ·   BR = VDD**


**00:07:17** 现在把左节点初始化为一，右节点初始化为零，准备把左边改写成零。<br>
Initialize the left node to one and the right to zero. Now write zero to the left.


**00:07:23** 写驱动器把左位线压低，右位线保持高电平，再让字线接通访问管。<br>
The write driver pulls the left bitline low and holds the right one high. The wordline enables access.


**00:07:29** 原先导通的左上拉管仍在补充电流，访问管必须把左节点往低处拉。<br>
The left pull-up initially supplies current. The access path must still pull that node down.


**00:07:34** 左节点一旦降得足够低，右边的反相器就会把右节点推高。<br>
Once the left node falls far enough, the right inverter raises the right node.


**00:07:39** 这又削弱了左上拉管，打开左下拉管，正反馈开始帮助写入。<br>
This weakens the left pull-up and turns on the left pull-down. Positive feedback now assists the write.


**00:07:44** 写一时交换两根位线的驱动方向，改由右侧低位线去压倒原来的高节点。<br>
To write one, reverse the bitline drive. The low right bitline now pulls down the previous high node.


**00:07:50** 两个方向的器件和走线未必完全对称，所以两个翻转方向都必须单独验证。<br>
Device and routing mismatch can break symmetry. Verify both write directions separately.


**00:07:56** 写完要撤掉外部强制条件，等单元独立保持一段时间，再重新读回。<br>
After writing, release external drive, let the cell hold on its own, then read it back.


### 00:08:02   02.06   练习：访问管加宽会发生什么

**CR = βPD / βAX  ·  WR = βAX / βPU**


**00:08:02** 假设你发现写入困难，想把访问管加宽，先估计一下读和写会怎样变化。<br>
Suppose writes are difficult and you widen the access device. Predict the effects on both operations.


**00:08:08** 这里给三种管子假定相对强度，下拉为二，访问为一，上拉为零点八。<br>
Assign illustrative relative strengths of two for pull-down, one for access and zero point eight for pull-up.


**00:08:14** 用下拉强度除以访问强度，原来的读强度比为二，访问管增强后降到一点六。<br>
Pull-down divided by access strength gives a read ratio of two. A stronger access device lowers it to 1.6.


**00:08:21** 这意味着读零时位线更容易抬高内部节点，要小心读扰变大。<br>
During a read of zero, the bitline can raise the internal node more easily, increasing disturb risk.


**00:08:25** 用访问强度除以上拉强度，写强度比则从一点二五提高到约一点五六。<br>
Access divided by pull-up strength gives a write ratio rising from 1.25 to about 1.56.


**00:08:31** 写低原来的高节点更有利，但访问管加宽还可能增加字线和位线负载。<br>
Pulling a high node low becomes easier, but wider access devices can load both wordlines and bitlines.


**00:08:37** 这里的强度是简化参数，实际要在相关偏置下比较电流，不能照搬这组比值。<br>
These strengths are simplified parameters. Compare currents at relevant biases before choosing ratios.


**00:08:43** 下一步就把两版电路放在相同条件下，同时测读稳定性和最短写入时间。<br>
Next, compare both circuits under identical conditions for read stability and minimum write time.


## 00:08:50   03  如何测量单元的稳定性

Measuring cell stability and writeability


### 00:08:53   03.01   从直流扫描得到蝴蝶曲线

**Q = f(QB)  ·  QB = g(Q)**


**00:08:53** 单元能正常读一次，离知道它能承受多大干扰还有距离，先从直流测试开始。<br>
One successful read tells us little about disturbance tolerance. Start with a DC test.


**00:08:59** 固定器件模型、电源和温度，先关掉字线，注明两根位线各自的偏置。<br>
Fix the device models, supply and temperature. Hold the wordline low and record both bitline biases.


**00:09:05** 在测试电路里断开反馈的信号连接，保留各侧访问管和原来的直流负载。<br>
Break the feedback signal paths in the testbench, retaining the access devices and DC loads.


**00:09:11** 把一侧反相器的输入从零慢慢扫到电源电压，记录每个输入对应的输出。<br>
Sweep one inverter input from ground to the supply and record its output at each step.


**00:09:17** 对另一侧重复扫描，尤其有器件失配时，不能直接复制第一次的结果。<br>
Repeat on the other side. With mismatch in particular, do not reuse the first transfer curve.


**00:09:22** 横轴统一表示左节点电压，纵轴统一表示右节点电压，所以一组数据要交换坐标。<br>
Use left-node voltage on the horizontal axis and right-node voltage on the vertical. Swap one curve's axes.


**00:09:29** 叠起来的两条曲线像蝴蝶的翅膀，交点是重新闭合反馈后可能的平衡状态。<br>
The curves form two butterfly wings. Their intersections are equilibria after restoring feedback.


**00:09:35** 正常双稳态下，两端交点对应存零和存一，中间交点附近的状态容易失稳。<br>
In normal bistable operation, the outer intersections store zero and one. The middle one is unstable.


### 00:09:42   03.02   量出保持和读取的噪声容限

**SNM = min(s₀, s₁)**


**00:09:42** 两条曲线之间的空间能给出一个抗干扰指标，叫静态噪声容限。<br>
The space between the curves gives a disturbance metric called static noise margin, or SNM.


**00:09:47** 先把两根坐标轴的电压刻度设成一样，再分别在两片叶子里放正方形。<br>
Use equal voltage scales on both axes and fit a square into each lobe.


**00:09:53** 让正方形的边平行于坐标轴，每一侧都找能完全放进去的最大边长。<br>
Keep the sides parallel to the axes and find the largest square that fits entirely inside each lobe.


**00:09:58** 例如两边分别能容下一百八十和一百四十毫伏，报告较小的一百四十毫伏。<br>
If the two side lengths are 180 and 140 millivolts, report the smaller value of 140 millivolts.


**00:10:04** 这项结果对应关字线时的保持能力，要测读稳定性，就换一套偏置再扫描。<br>
That result describes hold stability with the wordline off. Change the bias and repeat for read stability.


**00:10:10** 常见静态读测试把两根位线钳在高电平并打开字线，让低节点持续承受抬升。<br>
A common static read test clamps both bitlines high with the wordline on, stressing the low node continuously.


**00:10:17** 读偏置下较弱的一叶可能明显缩小，比较设计时必须把两套偏置分别列出来。<br>
The weaker lobe may shrink considerably under read bias. Report hold and read conditions separately.


**00:10:23** 真实位线会放电，字线也有脉宽，所以这个静态数值不能直接换算成读错概率。<br>
Real bitlines discharge and wordline pulses end. This static value alone does not give a read error rate.


### 00:10:30   03.03   写翻转点和电流曲线量的是什么

**Vtrip 越高，所需位线下摆越小**


**00:10:30** 接下来换个问题，左节点原来存一，左位线究竟要拉到多低才能写零？<br>
If the left node initially holds one, how low must its bitline go to write a zero?


**00:10:35** 这次恢复交叉反馈，打开字线，右位线保持高电平，左位线从电源电压往下扫。<br>
Restore feedback and enable the wordline. Keep the right bitline high and sweep the left down from supply.


**00:10:41** 沿原来状态逐步跟踪，左节点跳到低电平时，记录此刻的左位线电压。<br>
Follow the original state step by step. When the left node jumps low, record the left bitline voltage.


**00:10:47** 按这个定义，翻转点越高，位线只需下降更小的幅度就能改写。<br>
With this definition, a higher trip voltage means a smaller bitline drop is needed to write.


**00:10:53** 如果改报电源电压减去翻转点，指标优劣的方向也就跟着反过来。<br>
Reporting the supply minus the trip voltage reverses which direction is better.


**00:10:58** 还可以保持读偏置，用外加电压源慢慢抬高存零的内部节点，同时记录注入电流。<br>
Alternatively, under read bias, sweep the low storage node upward with a voltage source and record injected current.


**00:11:04** 得到的曲线常像字母 N，零电流交点给出平衡位置，峰值还能反映电流抗扰能力。<br>
The curve often resembles an N. Zero crossings locate equilibria, while peak current characterizes current tolerance.


**00:11:11** 这几种结果的测试端口和单位各不相同，引用写裕量时务必附上定义。<br>
These metrics differ in test terminal and unit. Always specify the definition when quoting write margin.


### 00:11:17   03.04   用真实时间窗判断是否写成功

**通过条件 = 撤去激励后保持并重读正确**


**00:11:17** 看这两条示意轨迹，左节点都短暂低于半电源电压，最后却只有一条写成了零。<br>
Both illustrative traces dip below half supply, yet only one ends up storing zero.


**00:11:23** 要复现实验，先写入相反的初值并读回确认，再施加目标数据和写入脉冲。<br>
To reproduce the test, write and verify the opposite state first, then apply the target data and write pulse.


**00:11:30** 给位线驱动器加上合理输出电阻，给字线设置有限边沿，记录单元端实际波形。<br>
Model driver resistance and finite wordline edges, then record actual waveforms at the cell.


**00:11:36** 先固定数据建立时间和位线驱动持续时间，只改变字线的有效脉宽。<br>
Fix data setup and bitline drive duration first. Vary only the active wordline pulse width.


**00:11:42** 撤掉写驱动并关闭字线后，给反馈留出恢复时间，再检查两个节点是否互补。<br>
After releasing drive and closing the wordline, allow recovery time and check that the nodes are complementary.


**00:11:48** 随后再读一次，要求输出正确，读完内部状态也不能被这次访问破坏。<br>
Then read once more. Require correct output and an intact internal state after the read.


**00:11:54** 脉冲变短可能使节点只走到一半就回翻，用第一次穿越中点判成功会过于乐观。<br>
A short pulse may let the node rebound partway through. The first midpoint crossing can be misleading.


**00:12:01** 临界脉宽取决于这些激励条件，换成更慢的位线，先前的答案也可能改变。<br>
Critical pulse width depends on these stimuli. Slower bitlines can change the result.


### 00:12:07   03.05   休眠时电源到底能降多低

**Pstandby = Vret × Ileak**


**00:12:07** 存储器长时间不工作时，可以考虑降低阵列电源，用更小的漏电功耗保存数据。<br>
During long idle periods, lowering the array supply can reduce leakage power while retaining data.


**00:12:14** 测试时先写入已知背景，关掉访问通路，按设定的斜率把电压降到候选值。<br>
Write a known pattern, disable access and ramp the supply down to the candidate voltage at a defined rate.


**00:12:20** 保持指定时长，等充放电电流消退后，再对电源电流取平均。<br>
Hold for a specified duration. Average the supply current after charging transients settle.


**00:12:26** 单电源情况下，待机功耗约等于保持电压乘平均漏电流，多电源则要分别计入。<br>
For one rail, standby power is retention voltage times average leakage current. Account for every rail if there are several.


**00:12:32** 按规定恢复电源，等外围和内部节点都稳定下来，再逐地址读回核对。<br>
Restore power as specified, let the periphery and internal nodes settle, then read back every address.


**00:12:38** 逐步降低候选电压，重复互补数据背景，就能找到这套条件下的保持边界。<br>
Step the candidate voltage down and repeat with complementary patterns to locate the retention boundary.


**00:12:44** 这个边界只回答数据能否保存，正常工作还要满足读出、写入和速度要求。<br>
This boundary addresses retention only. Active operation also requires successful reads, writes and timing.


**00:12:50** 最后还要算唤醒时间和进出休眠的能量，空闲太短时，降压反而可能更耗电。<br>
Include wake-up time and transition energy. A short idle interval can make voltage reduction cost more energy.


### 00:12:57   03.06   练习：缩小临界写脉宽的范围

**70 ps < Tcrit ≤ 75 ps**


**00:12:57** 最后做一道搜索练习，假设粗扫已经确认，在这段范围内脉冲越长越容易通过。<br>
For this exercise, assume a coarse sweep has confirmed monotonic success with increasing pulse width.


**00:13:04** 每次试验都恢复相同的初值和器件样本，六十皮秒写失败，一百皮秒写成功。<br>
Restore the same initial state and device sample each time. A 60-picosecond pulse fails and a 100-picosecond pulse passes.


**00:13:10** 取两个端点的中间值八十皮秒，假设重读正确，就把通过端降到八十。<br>
Test the midpoint, 80 picoseconds. A correct readback moves the passing bound down to 80.


**00:13:17** 接下来七十皮秒失败，说明临界值还得更大，再试七十五皮秒，结果通过。<br>
A 70-picosecond test fails, so the threshold is higher. The next test at 75 passes.


**00:13:23** 现在能说的结论是，临界脉宽大于七十皮秒，并且不超过七十五皮秒。<br>
The critical width is greater than 70 picoseconds and no more than 75 picoseconds.


**00:13:29** 要给这一个样本估算保守需求，应该用通过端，再判断是否需要继续细分。<br>
Use the passing bound as a conservative requirement for this sample, then decide whether to refine it.


**00:13:35** 如果长脉冲反而又失败，先检查写驱动撤除和字线重叠，别继续盲目二分。<br>
If a longer pulse fails again, inspect drive release and wordline overlap before continuing bisection.


**00:13:41** 这些数字只为演练搜索，设计验收还要交换写入方向，再扫电压、温度和器件失配。<br>
These numbers illustrate the search. Design validation must cover both write directions, supply, temperature and mismatch.


## 00:13:48   04  读写解耦与低压设计

Read isolation, port conflicts and low-voltage assists


### 00:13:51   04.01   八管单元怎样隔开读取路径

**读字线开启时，Q = 1 使读位线放电**


**00:13:51** 如果六管单元降压以后，读取时总是把零节点抬得太高，还能怎样处理？<br>
If a low-voltage six-transistor cell suffers excessive read disturb, what else can we change?


**00:13:57** 一种做法是保留原来的六个管子用于存储和写入，另外增加两个管子专门读。<br>
One option keeps six devices for storage and writing, then adds two dedicated read devices.


**00:14:03** 这两只管子串在独立读位线和地之间，上管由读字线控制，下管由左存储节点控制。<br>
They connect the read bitline to ground in series. The read wordline drives the top gate and the left node the bottom gate.


**00:14:10** 读之前先预充这根单端位线，写字线始终关闭，然后单独拉高读字线。<br>
Precharge the single-ended read bitline, keep the write wordline off and raise only the read wordline.


**00:14:16** 按图中的接法，左边存一时两管都开，读位线下降，存零时下管截止。<br>
With this wiring, a stored one turns on both devices and discharges the line. A stored zero keeps the bottom device off.


**00:14:22** 存储节点只接到读管的栅极，读位线不再通过导通的访问管直接抬高这个节点。<br>
The storage node drives a gate. The read bitline no longer pulls it up directly through an enabled access device.


**00:14:28** 于是可以分别优化读电流和写入能力，代价是更多器件、布线和外围控制。<br>
Read current and writeability can now be tuned separately, at the cost of extra devices, wiring and controls.


**00:14:34** 比较不同八管或十管方案时，先沿连接图追踪电流，管子数量本身说明不了极性。<br>
When comparing eight- or ten-device designs, trace the connections. The transistor count alone says nothing about polarity.


### 00:14:41   04.02   单端读出也有最迟判决时刻

**V放电(t) < V参考 < V保持(t)**


**00:14:41** 分开读写以后，单元内部更安稳了，外面的读位线却还有一个难题。<br>
Separate ports reduce internal disturb, but the read bitline still presents a challenge.


**00:14:46** 看下降较快的曲线，选中的单元正主动放电，判决太早时电压还没降下来。<br>
The faster trace shows an active discharge. A decision made too early sees too little voltage drop.


**00:14:53** 另一条曲线本来应该保持高电平，可是同列其余单元的读管关断后仍有漏电。<br>
The other trace should stay high, yet the disabled read devices in the rest of the column still leak.


**00:14:59** 这些小电流加起来，会让本该保持高电平的读位线也慢慢下降。<br>
These small currents add up and gradually discharge a bitline intended to stay high.


**00:15:04** 用固定参考电压判决时，主动放电的轨迹要低于参考，保持的轨迹要高于参考。<br>
At a fixed sensing reference, the active trace must be below the reference and the held trace above it.


**00:15:10** 如果等得太久，保持的轨迹也可能越过参考，于是读错另一种数据。<br>
Wait too long and the held trace may also cross the reference, producing the opposite read error.


**00:15:16** 验证时要改变同列未选单元的数据背景，因为存储内容会改变读管的偏置。<br>
Vary the contents of unselected cells in the same column. Stored data changes read-device bias.


**00:15:22** 缩短位线可以减少挂接的漏电支路，却要付出更多局部读出电路的面积。<br>
Shorter bitlines reduce the number of leaking branches, but require more local sensing circuitry.


### 00:15:28   04.03   没被写入的单元为什么也会翻转

**每行 128 位，整字写只更新 32 位**


**00:15:28** 回到每行四个字的例子，现在要修改其中一个字，整根写字线一起升高。<br>
Return to four words per row. To update just one word, the entire write wordline rises.


**00:15:34** 一百二十八个单元都接通了访问管，写驱动却只给三十二个目标位提供新数据。<br>
Access devices turn on in 128 cells, but only 32 target bits receive new data from write drivers.


**00:15:40** 剩下九十六位选中了行却没有选中列，这就是一种典型的半选状态。<br>
The remaining 96 bits are row-selected but column-unselected. This is a typical half-select condition.


**00:15:46** 如果未选位线原来预充到高电平，它们就会像六管单元读出时那样抬高低节点。<br>
If unselected bitlines were precharged high, they can lift low storage nodes just as in a six-transistor read.


**00:15:52** 即使八管单元的读口已经隔离，写字线打开时，原来的写通路仍可能引入这种扰动。<br>
Even with an isolated eight-transistor read port, the original write path can cause this disturbance during a write.


**00:15:58** 若再开字节掩码，只写八位，同一根写字线上就有一百二十位需要保留。<br>
With a byte mask writing only eight bits, 120 bits on the same write wordline must retain their contents.


**00:16:04** 可以把写字线分段单独选通，代价是更多局部译码，还要防止选通毛刺。<br>
Segmenting the write wordline limits access, at the cost of local decode logic and a need to suppress glitches.


**00:16:10** 测试时对同一地址连续反复写入，再读整行的其他字，专门寻找累积扰动。<br>
Stress one address with repeated writes, then read the other words in that row to check for cumulative disturb.


### 00:16:17   04.04   两个端口碰到同一地址怎么办

**端口数量、可并发操作、同址语义分开写**


**00:16:17** 八管单元有分开的读通路和写通路，并不自动具备两个都能任意读写的端口。<br>
Separate read and write paths in an eight-transistor cell do not automatically create two full read-write ports.


**00:16:23** 一个专读口配一个专写口，与两个独立读写口，能接受的请求组合明显不同。<br>
One read-only plus one write-only port accepts different request pairs from two independent read-write ports.


**00:16:29** 即使单元支持并发访问，也要核对译码器、位线和外围有没有共享资源冲突。<br>
Even when a cell supports concurrency, check decoders, bitlines and periphery for shared-resource conflicts.


**00:16:35** 最容易遗漏的情况是同址读写，读口该交出写入前的旧值，还是这次写入的新值？<br>
Same-address read and write are easy to overlook. Should the reader receive the old or the new data?


**00:16:42** 要返回新值，可以检测地址相等并旁路写数据，局部写时还得合并未改动的字节。<br>
For new data, detect matching addresses and forward the write. Partial writes also require merging unchanged bytes.


**00:16:49** 如果宏没有承诺冲突时的结果，就在上层仲裁，不能靠仿真语句的执行顺序猜答案。<br>
If the macro leaves the result unspecified, arbitrate upstream. Simulator statement order cannot define the hardware.


**00:16:55** 两个端口都写同一地址时，还要区分掩码是否重叠，明确哪些组合必须禁止。<br>
For simultaneous writes to one address, distinguish overlapping masks and explicitly forbid unsupported combinations.


**00:17:01** 异步端口没有共同的周期边界，需要按两个访问边沿的时间间隔检查冲突。<br>
Asynchronous ports have no shared cycle boundary. Check conflicts by the time separation between access edges.


### 00:17:08   04.05   低压辅助电路到底在帮助谁

**先定位失效模式，再选辅助电路**


**00:17:08** 低电压下如果主要失效是读扰，六管单元可以试着把读字线的高电平压低一点。<br>
If read disturb dominates at low supply, try a reduced high level on a six-transistor cell's read wordline.


**00:17:14** 访问管变弱，存零节点的抬升会减小，但位线放电也变慢，要重新检查感测时刻。<br>
Weaker access reduces low-node rise but slows bitline discharge. Recheck the sensing instant.


**00:17:21** 写入困难时可以短暂抬高写字线，增强访问管，不过同行半选单元也会受影响。<br>
A brief write-wordline boost can strengthen access, but also affects half-selected cells in the row.


**00:17:27** 另一种方法是把要写低的那根位线短暂拉到地以下，增加访问管的有效过驱动。<br>
Another option briefly drives the low bitline below ground to increase access-transistor overdrive.


**00:17:33** 也可以在写入期间降低局部单元电源，削弱上拉，同时检查共享供电的邻位能否保持。<br>
A local supply dip weakens the pull-up during writing. Check retention in neighboring cells on the same rail.


**00:17:40** 这些方法都要把辅助脉冲的幅度、宽度和相对时刻作为变量，找出允许范围。<br>
For each assist, sweep amplitude, width and relative timing to find an acceptable range.


**00:17:47** 尤其要对照工艺可靠性规则，检查器件各端最大压差、持续时间和重复次数。<br>
Check peak terminal voltages, stress duration and repetition against process reliability rules.


**00:17:53** 把辅助电路本身的面积、能量和恢复时间也算进去，才能公平比较几种方案。<br>
Include area, energy and recovery time of the assist circuitry itself for a fair comparison.


### 00:18:00   04.06   练习：算出单端读的可行窗口

**35 < t < 55  ·  取样 45，双侧各余 10**


**00:18:00** 现在用无量纲的教学时间，算一次判决窗口，所有时刻都从读字线开启算起。<br>
Use illustrative time units for a sensing-window exercise. Measure from read-wordline activation.


**00:18:06** 扫描所有候选位置，假定本该主动放电的位线，最慢在时刻三十越过参考电压。<br>
Across the candidate locations, assume the slowest active discharge crosses the reference at time 30.


**00:18:13** 本该保持高电平的位线受漏电影响，最快在时刻六十就会降到参考电压。<br>
Among bitlines meant to stay high, the earliest leakage-driven reference crossing is at time 60.


**00:18:19** 判决必须晚于三十，又早于六十，现在给两侧分别预留五个单位的时间预算。<br>
Sense after 30 but before 60. Now reserve five units of timing budget on each side.


**00:18:25** 左边界向右移到三十五，右边界向左移到五十五，中间还剩二十个单位。<br>
The lower bound moves to 35 and the upper bound to 55. The remaining window spans 20 units.


**00:18:31** 选择中间的四十五作为判决时刻，到两边各有十个单位的剩余裕量。<br>
Sensing at the midpoint of 45 leaves ten units of additional margin on either side.


**00:18:37** 如果外部截止时间又要求四十二以前判完，就得把右边界进一步收紧。<br>
If the external deadline requires a decision before 42, tighten the upper bound further.


**00:18:42** 这种寻找公共窗口的思路，也能用在接下来要分析的阵列控制和近远端时序上。<br>
We can apply the same common-window reasoning to array control and near- versus far-end timing.


## 00:18:49   05  从地址到物理列

From an address to a physical column


### 00:18:52   05.01   读源码时先追一个数据位

**sram_1bank → bank → port_data**


**00:18:52** 假设一次读操作只有一个数据位出错，你会去阵列里查哪一个单元？<br>
If just one bit of a read is wrong, which cell in the array would you inspect?


**00:18:58** 我们用开源存储器编译器 OpenRAM，版本固定在一点二点五十。<br>
We will use the open-source memory compiler OpenRAM, pinned to version 1.2.50.


**00:19:03** 这个例子只有一个存储体，一个端口承担读和写，先关掉备用行列。<br>
Our example has one bank, one shared read/write port, and initially no spare rows or columns.


**00:19:08** 进入单存储体顶层，可以找到输入寄存器、控制逻辑和存储体实例。<br>
In the single-bank top level, find the input registers, control logic and bank instance.


**00:19:14** 展开存储体，先看行地址端口和列译码器，弄清哪一行、哪几列被选中。<br>
Inside the bank, trace the row address port and column decoder to find the active row and selected columns.


**00:19:20** 接着沿位线走进数据端口，找到负责这个输出位的感应放大器。<br>
Next, follow the bitlines into the data port to find the sense amplifier for that output bit.


**00:19:25** 实际操作时，把每一级实例名和引脚名都记下来，稍后就能用它们追查波形。<br>
Record the instance and pin names at each level. They will help you locate the waveforms later.


### 00:19:32   05.02   容量固定，阵列能有多宽

**256 × 32 = 8192 bit = 1 KiB**


**00:19:32** 存储器有二百五十六个字，每个字三十二位，总容量是一千零二十四字节。<br>
There are 256 words of 32 bits each, for a total of 1,024 bytes.


**00:19:38** 在配置文件里，专门有一个参数，决定一条物理字线上排几个逻辑字。<br>
The words_per_row parameter sets the number of logical words on each physical wordline.


**00:19:44** 每行放一个字，核心有二百五十六行，三十二列，每一列都对应一个输出位。<br>
With one word per row, the core has 256 rows and 32 columns, one per output bit.


**00:19:50** 改成每行两个字，行数减半，列数翻倍，每两列要共用一路读写外围。<br>
Two words per row halve the row count and double the columns. Each column pair shares one read/write path.


**00:19:56** 每行放四个字，就得到六十四行、一百二十八列，后面主要分析这种组织。<br>
Four words per row give 64 rows and 128 columns. This will be our main organization.


**00:20:02** 单元尺寸固定时，行数减少通常让位线变短，横向列数增加又会拉长字线。<br>
At a fixed cell pitch, fewer rows usually shorten bitlines, while more columns lengthen wordlines.


**00:20:09** 编译器能按单元尺寸估算接近方形的核心，实际选型还要比较外围和延迟。<br>
The compiler can estimate a nearly square core from cell dimensions. Also compare periphery and delay.


### 00:20:15   05.03   一次四选一究竟选了几列

**row = A[7:2]     way = A[1:0]**


**00:20:15** 现在给八位字地址分工，最高六位送去选行，最低两位负责组内选列。<br>
Split the eight-bit word address. The upper six bits select the row, and the lower two select a column within each group.


**00:20:21** 地址零到三使用同一条字线，直到地址四，行译码器才换到下一行。<br>
Addresses zero through three share a wordline. Address four moves to the next row.


**00:20:26** 从左向右按逻辑列号每四列分成一组，第一组的四列都服务于最低数据位。<br>
Group logical columns in fours. All four columns in the first group serve the least significant data bit.


**00:20:32** 假设最低两位表示二，那么每组都选编号二的那一路，也就是组内第三列。<br>
If the low bits encode two, every group selects way two, the third column counting from zero.


**00:20:38** 三十二组同时完成选择，恰好接通三十二对位线，读出一个完整的字。<br>
All 32 groups select in parallel, connecting 32 bitline pairs for one complete word.


**00:20:44** 这里有三十二个感放和三十二个写驱动，改变每行字数，字宽仍然不变。<br>
There are 32 sense amplifiers and 32 write drivers. Changing words per row leaves the word width unchanged.


**00:20:50** 因此从一改到四，普通预充单元增至一百二十八个，感放数量却维持原值。<br>
Going from one to four words per row raises the data precharger count to 128 while keeping the sense amp count fixed.


### 00:20:57   05.04   用源码探查反查出错位置

**A = 173, D[19] → (43, 77)**


**00:20:57** 回到出错的那一位，假设字地址是一百七十三，报告标出数据位编号十九。<br>
Return to the failing bit. Suppose the word address is 173 and the report flags data bit 19.


**00:21:03** 下面所有编号都从零开始，地址除以四，商是四十三，余数是一。<br>
All indices start at zero. Dividing the address by four gives a quotient of 43 and a remainder of one.


**00:21:09** 商就是数据行号，余数就是每一组四选一开关应该接通的支路编号。<br>
The quotient is the row index. The remainder is the selected way in every four-to-one switch.


**00:21:14** 十九乘四得到这一组的起始列七十六，再加一，得到数据列七十七。<br>
Nineteen times four gives the group's starting column, 76. Add one to obtain data column 77.


**00:21:20** 反过来，列号七十七除以四，商还原数据位，余数还原地址最低两位。<br>
In reverse, dividing column 77 by four recovers the bit index and the two low address bits.


**00:21:26** 运行配套的源码探查脚本，打开四路复用地址表，按地址和数据位筛选这一条。<br>
Run the accompanying source probe and filter the four-way address map by address and data bit.


**00:21:33** 脚本调用了原始映射方法，表里的行列属于数据核心，实际版图坐标还要再换算。<br>
The script calls the original mapping methods. The table gives data-core indices that still need physical coordinate mapping.


### 00:21:40   05.05   工艺覆盖怎样改变阵列

**128 + 1 = 129**


**00:21:40** 相同的逻辑组织，换一份工艺配置，生成器实际调用的阵列类就可能变了。<br>
With identical logical organization, a different technology configuration can select another array class.


**00:21:46** 模块工厂优先采用显式用户覆盖，再看工艺覆盖，最后才用默认实现。<br>
The factory gives explicit user overrides priority, followed by technology overrides and then the default implementation.


**00:21:52** 打开 SKY130 工艺目录下的技术入口，默认会选用赛普拉斯单元配置。<br>
The SKY130 technology entry point selects the Cypress cell configuration by default.


**00:21:58** 这个分支要求把副本列算进去以后，总列数必须是偶数。<br>
This branch requires an even total column count after replica columns are included.


**00:22:02** 数据列有一百二十八个，再加一个副本列得到奇数，恰好过不了这项检查。<br>
Our 128 data columns plus one replica column make an odd number, which fails this check.


**00:22:09** 增加一列备用列可以满足这项奇偶约束，其他规则与接口变化仍要单独检查。<br>
Adding one spare column satisfies this parity check. Other rules and interface changes still need review.


**00:22:15** 仓库里的微型示例显式选择了另一套单元配置，复现实验时别漏掉这个区别。<br>
The tiny example explicitly selects a different cell configuration. Keep that distinction when reproducing results.


### 00:22:21   05.06   练习，备用行列会改接口吗

**64 + 1 = 65 > 2^6**


**00:22:21** 试着预测一下，给四路复用的例子各加一条备用行和备用列，接口会怎样变？<br>
Predict how the four-way example's interface changes if we add one spare row and one spare column.


**00:22:27** 先只看行数，从六十四行增加到六十五行，原来的六位行地址刚好不够用。<br>
Start with the rows. Moving from 64 to 65 makes the original six row address bits insufficient.


**00:22:34** 行地址扩成七位，组内选列仍然占两位，所以总地址宽度变成九位。<br>
The row address grows to seven bits. The two way-select bits remain, giving nine address bits in total.


**00:22:40** 再看备用列，这个版本生成的行为模型有三十三位数据，还有独立的备用写使能。<br>
With the spare column, this version's behavioral model has 33 data bits and a separate spare write enable.


**00:22:46** 九位能编码五百一十二个数，但物理阵列并没有因此多出一倍的普通存储空间。<br>
Nine bits encode 512 values, but the physical array has not doubled its normal storage capacity.


**00:22:52** 系统还要规定哪些地址有效，谁来保存坏地址，修复时如何改送到备用资源。<br>
The system must define legal addresses, where fault addresses are stored, and how accesses are redirected to spares.


**00:22:58** 对照两份行为模型的端口声明，就能在连入上层系统之前发现这些接口差别。<br>
Compare the port declarations in both behavioral models to catch these interface differences before integration.


## 00:23:05   06  让整行单元共享读写电路

Decoders, bitlines and shared peripherals


### 00:23:08   06.01   六位行地址如何驱动六十四行

**4 × 4 × 4 = 64**


**00:23:08** 如果给每行都配一个六输入逻辑门，地址线要驱动大量重复的输入电容。<br>
A six-input gate on every row would load the address lines with many repeated input capacitances.


**00:23:14** 看通用分级译码器的源码，六个地址位被拆成三组，每组只处理两位。<br>
In the generic hierarchical decoder, the six address bits are split into three groups of two.


**00:23:19** 每组译出四根线，稳定后只有一根有效，三组一共得到十二根预译码线。<br>
Each group produces four lines, one active after settling. The three groups give 12 predecode lines.


**00:23:25** 每一行从三组里各取一根线做逻辑与，能组成四乘四乘四种选择。<br>
Each row ANDs one line from each group, giving four times four times four possible selections.


**00:23:30** 这让末级逻辑可以共享前级结果，代价是增加了预译码线的负载和布线。<br>
The final gates reuse the predecode results at the cost of extra routing and predecode loading.


**00:23:36** 行号确定以后，还得等字线使能到达，末级驱动才会接通整行访问管。<br>
Even after a row is selected, its driver waits for wordline enable before turning on the row's access transistors.


**00:23:42** 要特别检查多个地址位同时翻转的访问，观察字线打开时译码结果是否已经稳定。<br>
Test accesses where many address bits change together. Check whether decoding has settled when the wordline turns on.


### 00:23:49   06.02   预充和均衡分别解决什么

**Vcm = (VBL + VBR) / 2**


**00:23:49** 假设刚刚写入零，一根位线接近地，另一根接近电源，下一拍偏偏要读一。<br>
Suppose a write of zero leaves one bitline near ground and the other near supply. The next cycle must read one.


**00:23:55** 如果保留原来的电压差，新单元先要抵消旧信号，才有机会建立相反的差分。<br>
With that residual voltage, the new cell must first cancel the old signal before developing the opposite differential.


**00:24:01** 通用预充单元用了三只电路开关，其中两只把两根位线分别拉向电源。<br>
The generic precharge cell uses three PMOS switches. Two pull the bitlines up to the supply.


**00:24:07** 第三只开关跨接在两根位线之间，让两侧共享电荷，更快消除原有的差别。<br>
A third switch bridges the bitlines so that charge sharing reduces the initial difference faster.


**00:24:13** 图中两条示意曲线逐渐靠近，注意电压差接近零时，平均电压仍可能偏低。<br>
The two illustrative traces converge. Their difference may be near zero while their average is still too low.


**00:24:19** 因此预充结束要量两个数，一个是两侧平均的共模电压，另一个是残余差分。<br>
Measure both the common-mode voltage, the average of the two lines, and the residual differential at the end of precharge.


**00:24:26** 读之前还要确认开关确实关断，否则持续上拉会与单元放电形成竞争。<br>
Verify the switches turn off before the read. Otherwise the pull-ups fight the cell's discharge current.


### 00:24:32   06.03   穿过列开关，差分还剩多少

**Δt ≈ C × ΔV / I**


**00:24:32** 看四选一开关，每一对原始位线各用两只传输管，两只管共享一根列选信号。<br>
Each raw bitline pair uses two pass transistors controlled by one column-select signal in this four-way mux.


**00:24:39** 四根选择线在有效访问期间只能开一路，否则不同列的电荷会互相影响。<br>
Only one of the four select lines should be active during the access. Otherwise different columns can share charge.


**00:24:45** 读的时候，先把单元放电电流近似看成常数，用电荷守恒估算信号建立时间。<br>
For a first read estimate, treat the cell discharge current as constant and use charge conservation.


**00:24:52** 假设有效电容一百飞法，目标摆幅五十毫伏，单元提供十微安放电电流。<br>
Assume 100 femtofarads of effective capacitance, a 50-millivolt target swing, and 10 microamps of discharge current.


**00:24:57** 电容乘摆幅得到五飞库仑，再除以电流，得到半纳秒的粗略估计。<br>
Capacitance times swing gives five femtocoulombs. Dividing by current gives a rough estimate of half a nanosecond.


**00:25:03** 真实开关有导通电阻，感放端还有额外电容，原始位线和输出端不会同步变化。<br>
Switch resistance and sense-input capacitance mean the raw bitline and mux output do not move in lockstep.


**00:25:09** 这道算例只用于估计量级，决定感放何时能开，必须看开关后面的实际差分。<br>
This example gives only the scale. To set sense timing, inspect the actual differential after the mux.


### 00:25:16   06.04   感放如何把微小差异变成逻辑值

**ΔVeff = ΔVin − Vos**


**00:25:16** 这里单独看另一个工艺库里四十五纳米的感放网表，借它说明锁存式感放原理。<br>
For a latch-type sense amp example, inspect the FreePDK45 sense amplifier netlist from a separate technology library.


**00:25:22** 使能为低时，两个输入开关导通，内部节点跟随位线，底部放电通路关断。<br>
With enable low, two input switches conduct, internal nodes track the bitlines and the tail path is off.


**00:25:29** 使能升高以后，输入开关关断，底部通路接通，交叉耦合的两侧开始再生。<br>
As enable rises, the inputs disconnect, the tail turns on, and the cross-coupled sides start to regenerate.


**00:25:35** 略低的一侧会促使对侧维持更高电压，对侧又反过来把这一侧拉得更低。<br>
The slightly lower side helps keep the opposite node higher, which in turn pulls the lower side down further.


**00:25:41** 两边器件有失配，就像输入端多了一份有方向的偏差，这叫输入等效失调。<br>
Device mismatch acts like a signed input bias. This is the input-referred offset.


**00:25:47** 假设有效信号三十毫伏，不利失调二十毫伏，忽略噪声后只剩十毫伏。<br>
For a 30-millivolt input and 20 millivolts of opposing offset, only 10 millivolts remain before noise.


**00:25:53** 净差分很小时，再生可能来不及完成，所以要对两种极性都测判决方向和用时。<br>
A tiny net differential may resolve too slowly. Check both decision polarity and resolution time for each input polarity.


### 00:26:00   06.05   写驱动与感放共用一对线

**DIN = 0 → BL ↓ , BR ↑**


**00:26:00** 把视线移回列开关的公共端，可以看到感放的输入和写驱动的输出接在一起。<br>
At the shared mux nodes, the sense amplifier inputs and write driver outputs connect to the same pair of wires.


**00:26:06** 读操作时，写驱动的输出应当进入高阻状态，让单元建立的小信号保留下来。<br>
During a read, the write driver outputs should be high impedance to preserve the small signal developed by the cell.


**00:26:12** 写操作时，先禁止感放再生，再让写驱动把一对互补电平送回选中的位线。<br>
During a write, disable sense regeneration and drive complementary levels back through the mux to the selected bitlines.


**00:26:18** 沿用刚才的工艺库，输入零时，写驱动拉低正位线，同时拉高反位线。<br>
In the same library example, a zero input drives BL low and BR high.


**00:26:24** 到单元这一路还要经过列开关和长导线，低电平到达时可能已经被抬高。<br>
The path to the cell includes the column switch and long wiring. The local low level may rise under load.


**00:26:30** 如果只加宽写驱动，开关仍然很窄，串联电阻就可能限制进一步的改善。<br>
If only the driver is widened while the mux stays narrow, its series resistance may limit the improvement.


**00:26:36** 实际调试可同时量开关两侧电压和存储节点，再撤掉驱动、关字线、重读确认。<br>
Probe both sides of the switch and the storage nodes, then release the driver, close the wordline and read back.


### 00:26:44   06.06   练习，哪些字节必须保持原值

**WMASK[3:0] = 0101**


**00:26:44** 给三十二位数据总线配置八位写粒度，每个字节都有一位高有效写掩码。<br>
With a 32-bit data bus and eight-bit write granularity, each byte has one active-high write mask bit.


**00:26:49** 这四位掩码分别和总写使能做逻辑与，再控制对应的八个写驱动。<br>
Each of the four mask bits is ANDed with the global write enable to control eight write drivers.


**00:26:55** 现在让整字初值全为零，输入数据全为一，掩码从高到低是零一零一。<br>
Start with an all-zero word. Write all ones with a mask of zero, one, zero, one from most to least significant.


**00:27:01** 最低位掩码为一，所以编号零到七的数据位全要写一，接下来的八位维持零。<br>
The low mask bit is set, so bits zero through seven become ones. The next eight bits stay zero.


**00:27:06** 同理，编号十六到二十三的数据位写一，最高八位也应该全部保留为零。<br>
Likewise, bits 16 through 23 become ones, while the highest eight bits must stay zero.


**00:27:12** 注意被屏蔽的字节仍然共享同一条字线，虽然写驱动关闭，访问管仍然可能打开。<br>
The masked bytes still share the wordline. Even with their write drivers off, their access transistors may be on.


**00:27:19** 把初值和新数据互换再测一次，同时重读同一物理行的其他字，检查半选扰动。<br>
Swap the old and new data and repeat. Read the other words on that physical row to check for half-select disturb.


## 00:27:26   07  版图、互连与路径验证

Floorplanning, interconnect and physical checks


### 00:27:29   07.01   从版图坐标读懂信号方向

**WL →     BL ↓     WD ↑**


**00:27:29** 眼前这张图按单端口存储体的相对坐标绘制，实际尺寸要到生成的版图里测量。<br>
This sketch follows the relative positions in the single-port bank. Measure actual dimensions in the generated layout.


**00:27:35** 先定位最大的单元阵列，沿它的左边找到行译码器和一排字线驱动器。<br>
Locate the main array first. Along its left edge are the row decoder and the wordline drivers.


**00:27:41** 字线从左往右进入各行，位线沿列向下接入读写外围，列译码器则在左下方。<br>
Wordlines enter from the left. Bitlines run down to the data periphery, and the column decoder sits at bottom left.


**00:27:47** 从阵列向下看，先是预充，然后是列开关、感放、写驱动以及可选的掩码电路。<br>
From the array outward, the order is precharge, column mux, sense amps, write drivers and optional mask logic.


**00:27:54** 读信号向下进入感放，写信号沿反方向送入阵列，两条路径共用列开关。<br>
Read signals travel down to the sense amplifiers. Writes go back up to the array through the same column mux.


**00:28:00** 再往外一层，控制器靠近存储体左侧，数据和掩码寄存器沿下方通道排列。<br>
At the next level, the controller sits to the bank's left. Data and mask registers line the lower routing channel.


**00:28:06** 顶层程序先估计通道宽度，再按试布线所需空间调整寄存器位置，避免挤占走线。<br>
The top level estimates channel space, then adjusts register placement based on trial routing to leave room for wires.


### 00:28:14   07.02   单元镜像和外围对齐

**xSA[i] ← xcol[4 × i]**


**00:28:14** 假设直接用单元宽度乘列号去放预充电路，为什么越靠右，引脚可能偏得越远？<br>
Why might precharge pins drift farther out of alignment to the right if we simply multiply column index by cell width?


**00:28:20** 先看工艺阵列的重复图案。相邻位置可能用不同版本的单元，还要做镜像。<br>
Inspect the repeating technology-specific tile. Adjacent sites can use different cell variants and orientations.


**00:28:26** 检查拼接时，可以先取两行两列，核对电源轨、阱边界和两根位线能否接上。<br>
Start with a two-by-two tile. Check continuity of power rails, well boundaries and both bitlines across each seam.


**00:28:33** 工艺还可能在单元之间插入字线连接结构，阵列四周另外布置封边和角单元。<br>
The technology can insert wordline straps between cells and add edge caps and corner cells around the array.


**00:28:39** 忽略中间结构，每少算一段宽度，右侧所有位置都会积累一份横向误差。<br>
Each omitted internal structure adds another horizontal error to every site on its right.


**00:28:45** 生成器向阵列查询实际数据列坐标，预充逐列对齐，感放则每四列取一个位置。<br>
The generator queries actual column offsets. Prechargers align to each column and sense amps use one site per four columns.


**00:28:52** 验证时还要沿引脚追到真实网络，镜像以后，屏幕上的左右关系可能发生变化。<br>
Trace each pin to its actual net as well. Mirroring can swap its apparent left and right positions.


### 00:28:59   07.03   为什么线长翻倍可能慢得更多

**τwire ≈ r × c × L² / 2**


**00:28:59** 现在沿字线向右走，把一条均匀的金属线切成很多短段，每段都有电阻和电容。<br>
Follow a wordline to the right. Split a uniform metal wire into many short sections, each with resistance and capacitance.


**00:29:05** 靠近驱动器的第一段电阻，需要给后面整条线上的电容充电，负担最重。<br>
The first resistor near the driver carries the charging current for the entire downstream line and sees the largest load.


**00:29:11** 靠近末端的电阻只负责很少一部分电容，所以不能把全部线电容都堆在末端。<br>
A resistor near the end sees little downstream capacitance. Lumping all the wire capacitance at the end misses this.


**00:29:17** 用埃尔默近似，把每一段电阻乘以下游电容，再把这些乘积加起来。<br>
In the Elmore approximation, multiply each segment resistance by its downstream capacitance and sum the products.


**00:29:22** 对均匀长线，单独的线延迟项趋近于总线电阻乘总线电容，再除以二。<br>
For a uniform wire, the intrinsic wire term approaches half the product of its total resistance and total capacitance.


**00:29:28** 同一截面的线长翻倍，电阻和电容都翻倍，这一项就变成原来的四倍。<br>
Doubling the length at fixed cross section doubles both resistance and capacitance, quadrupling this term.


**00:29:34** 实际访问还包含驱动电阻、单元栅电容和译码延迟，不能把四倍直接套给整个宏。<br>
An access also includes driver resistance, cell gate loading and decoding delay. The fourfold factor does not apply to the whole macro.


### 00:29:41   07.04   把一条长字线分成几段

**128 / 32 = 4**


**00:29:41** 如果最右边的字线上升太慢，除了增大驱动，还可以把字线分成几个局部段。<br>
If the far-right wordline rises too slowly, consider local wordline segments as well as a stronger driver.


**00:29:47** 举个通用结构的例子，一百二十八列按每段三十二列划分，得到四个局部阵列。<br>
In a generic example, 128 columns split into groups of 32 give four local arrays.


**00:29:53** 全局字线横跨多个局部阵列，先驱动缓冲器，再由各缓冲器驱动本段单元。<br>
A global wordline spans those arrays and feeds buffers. Each buffer drives the cells in its own segment.


**00:30:00** 本地驱动的负载变小，边沿更容易变陡，同时也多了一层门延迟和面积开销。<br>
Each local driver sees a lighter load and can sharpen the edge, at the cost of another gate delay and more area.


**00:30:06** 在这个版本里，启用局部阵列后，前级驱动会调整极性，补偿本地反相级。<br>
In this version, enabling local arrays changes the upstream driver polarity to compensate for local inversion.


**00:30:12** 所以检查波形时，要从全局线一直追到单元栅极，先确认哪一个边沿真正选中它。<br>
Trace the global wire all the way to the access gate. Identify which local edge actually selects the cell.


**00:30:19** 还要比较第一段和最后一段的开启和关闭时间，看看分段后脉宽偏差是否改善。<br>
Compare turn-on and turn-off times in the first and last segments to see whether segmentation improves pulse-width variation.


### 00:30:26   07.05   四个角落各自暴露什么问题

**Vlocal = VDDlocal − VSSlocal**


**00:30:26** 回到没有分段的存储体，先把左下角当作近端，因为它靠近行驱动和数据外围。<br>
Return to the unsegmented bank. The lower-left cell is near both the row driver and the data periphery.


**00:30:32** 右下角的位线返回距离仍然短，字线却很长，适合排查横向分发问题。<br>
At bottom right the bitline return is still short but the wordline path is long, highlighting horizontal distribution.


**00:30:38** 左上角则相反。固定一列比较上下两行，还能让两个地址共用同一个感放。<br>
The upper left reverses the paths. Comparing two rows in one column also keeps the same sense amplifier.


**00:30:44** 右上角两条路径都长，是重点候选。实际最差点还可能落在内部或拼接边界。<br>
The upper right has two long paths and deserves attention. The worst case may still be inside the array or at a seam.


**00:30:51** 例如大量写驱动同时翻转，电源线压降和地线抬升会一起缩小本地可用电压。<br>
For example, many simultaneous writes can cause supply droop and ground bounce, both reducing the local supply span.


**00:30:57** 邻线翻转还会经耦合电容影响目标线，差分两侧受到的干扰未必一样大。<br>
Neighbor transitions also couple into the victim wire. The two sides of a differential pair may see unequal disturbances.


**00:31:03** 给同一地址换几种相邻数据背景，同时保存局部电源和信号波形，方便区分原因。<br>
Repeat the same address with different neighboring data patterns. Save local supplies and signals together to isolate the cause.


### 00:31:10   07.06   练习，版图检查通过为何还读错

**DRC → LVS → PEX → SPICE**


**00:31:10** 现在做一道排障题，原理图能读对，版图的两项检查也通过了，后仿却读错。<br>
Try this diagnosis. The schematic reads correctly and both physical checks pass, yet the post-layout read fails.


**00:31:17** 设计规则检查主要核对几何约束，比如两根金属线之间的距离是否足够。<br>
Design rule checking tests geometric constraints such as the minimum spacing between metal wires.


**00:31:23** 版图与原理图比对检查器件和连接关系，两项通过仍可能存在很大的互连延迟。<br>
Layout versus schematic checks devices and connectivity. Even when both tests pass, interconnect delay can be substantial.


**00:31:29** 先打开寄生提取网表，确认字线和位线确实分出了电阻段，还要核对耦合设置。<br>
Inspect the extracted netlist. Check that wordlines and bitlines have resistive segments, and verify coupling settings.


**00:31:36** 用相同激励和器件模型做对照，先加电容，再加完整电阻网络，观察故障何时出现。<br>
Hold stimuli and device models fixed. Compare capacitance-only and full RC cases to see when the failure appears.


**00:31:43** 若只有加入电阻后才读错，就对齐外部时钟，逐段比较字线到达和感放输入差分。<br>
If only the resistive case fails, align to the external clock and compare wordline arrival and sense-input differential stage by stage.


**00:31:50** 最后核对本地感放使能的变化。数据变慢和控制提前，都可能造成同一种读错。<br>
Finally check local sense-enable timing. Slower data or an earlier control edge can produce the same read error.


## 00:31:57   08  从时钟沿推导副本控制时序

Clock phases and replica-bitline timing


### 00:32:00   08.01   先区分采样沿和访问阶段

**C = cs & clk_buf     B = cs & !clk_buf**


**00:32:00** 接下来只分析默认单读写端口。先假设连续访问已经稳定，每一拍都选中这个宏。<br>
Focus on the default single read/write port. Assume steady back-to-back accesses with the macro selected on every cycle.


**00:32:07** 图里读使能和写使能画在一起，方便比较，它们代表两次不同的访问。<br>
The read and write enables are overlaid for comparison. They belong to two different accesses.


**00:32:12** 在时钟上升沿，输入寄存器采样地址、写数据和掩码，控制寄存器采样片选和写命令。<br>
At the rising edge, input registers capture address, write data and masks. Control registers capture chip select and write control.


**00:32:20** 外部片选和写控制都是低有效，内部为了方便，分别得到高有效的选择和写入条件。<br>
External chip select and write control are active low. The controller also forms active-high select and write conditions.


**00:32:26** 把内部片选和缓冲后的时钟相与，得到图中高电平阶段的条件，记作字母 C。<br>
AND the internal select with the buffered clock to get the selected high phase, labeled C.


**00:32:33** 再把内部片选和反相时钟相与，得到低电平阶段的条件，记作字母 B。<br>
AND the internal select with the inverted clock to get the selected low phase, labeled B.


**00:32:39** 高电平阶段准备预充和译码，低电平阶段发出字线使能，真正的边沿还要经过门延迟。<br>
The high phase allows precharge and decoding. The low phase launches wordline enable. Actual edges include gate delays.


### 00:32:46   08.02   副本位线到底复制了哪一段

**R = delayed(!rbl_bl)**


**00:32:46** 控制器还需要一个参考，估计单元和位线大概工作了多久，这就引出了副本位线。<br>
The controller needs a timing reference for the cell and bitline path. That is the role of the replica bitline.


**00:32:52** 单端口通用阵列把副本列放在左侧，在底部安排一条专用的副本字线。<br>
The generic single-port array places the replica column on the left and a dedicated replica wordline along the bottom.


**00:32:58** 专用驱动器直接接收字线使能，它绕开了普通地址译码器，所以路径已经有了区别。<br>
The dedicated driver receives wordline enable directly. Its path differs because it bypasses normal row-address decoding.


**00:33:04** 普通字线也接入副本列，分析放电贡献时，要查副本单元的连接和实际选中状态。<br>
Normal wordlines also enter the replica column. Trace replica-cell connections and selection to determine discharge contributions.


**00:33:11** 副本位线充到高电平，经过奇数级反相器以后，控制器收到的反馈会变低。<br>
When the replica bitline charges high, the odd number of inverters eventually drives the feedback low.


**00:33:17** 反过来，副本位线放电以后，反馈会延迟升高，下面把这个反馈叫作信号 R。<br>
Conversely, replica discharge makes the feedback rise after a delay. We call that delayed feedback R.


**00:33:24** 它能跟踪部分共同变化，真实列的局部失配、布线和感放偏差仍要另外验证。<br>
It tracks some shared variation. Local mismatch, routing and sense offset on real columns still need separate checks.


### 00:33:31   08.03   为什么预充只占高电平的一段

**p_en_bar = !(C & R)**


**00:33:31** 把时间拨回上升沿前一刻。上一拍的副本位线已经放电，反馈还是高电平。<br>
Rewind to just before the rising edge. The previous access has discharged the replica bitline, leaving feedback high.


**00:33:37** 上升沿传入以后，低电平阶段结束，字线使能撤销，读操作的感放也开始关闭。<br>
As the rising edge propagates, the low phase ends. Wordline enable drops and any active read sense amps begin turning off.


**00:33:44** 此时高电平阶段的条件成立，旧反馈还没消失，两者经过与非门得到低电平。<br>
The selected high phase is now active and the old feedback remains high, so the NAND output goes low.


**00:33:50** 预充控制恰好是低有效，于是普通位线和副本位线开始向电源电压恢复。<br>
Precharge is active low, so the data bitlines and replica bitline begin returning toward the supply voltage.


**00:33:56** 副本位线上升经过反相延迟链，反馈降为零，与非门的输出就重新回到高电平。<br>
The rising replica bitline propagates through the inverting delay chain. Feedback falls to zero and the NAND output returns high.


**00:34:03** 这样一来，即使时钟还没有下降，预充也能提前结束，实际脉宽取决于反馈路径。<br>
Precharge can therefore end before the clock falls. Its actual pulse width depends on the feedback path.


**00:34:09** 要到最慢的实际位线上测恢复程度，副本已经充高，并不能说明每一列都已经均衡。<br>
Measure recovery on the slowest real bitlines. A charged replica does not establish that every data pair has equalized.


### 00:34:17   08.04   同一个反馈沿为何既开又关

**s_en = R & B & !we**


**00:34:17** 现在来到下降沿，低电平阶段开始，反馈已经复位，字线使能经过缓冲传出去。<br>
At the falling edge, the low phase begins. Feedback has reset and wordline enable propagates through its buffer.


**00:34:23** 先看读操作，普通字线打开后单元发展差分，同时副本字线也会启动放电。<br>
For a read, the selected wordline lets the cell develop a differential. The replica wordline also starts discharge.


**00:34:30** 读模式允许感放工作，但低电平阶段和反馈必须同时有效，控制器才会发出读使能。<br>
Read mode permits sensing, but both the selected low phase and feedback must be high to assert sense enable.


**00:34:37** 所以要等反馈由低变高，感放才开始开启，随后还要经过通向各个感放的分发线。<br>
The rising feedback launches sense enable, which must then propagate along the distribution wires to each amplifier.


**00:34:44** 再看写操作，写命令有效、处于低电平阶段、反馈为低，这三项相与打开写驱动。<br>
For a write, the write command, selected low phase and inverted feedback are ANDed to enable the write drivers.


**00:34:50** 同一个反馈上升沿会让反相信号变低，于是写驱动开始关闭，普通字线仍然打开。<br>
The same rising feedback edge takes its complement low. Write drivers begin turning off while the wordline remains active.


**00:34:57** 本例的字线使能跟随低电平阶段，直到下一次上升沿传来，字线才会关闭。<br>
Here wordline enable follows the selected low phase. The wordline closes only after the next rising edge propagates.


### 00:35:04   08.05   更换控制器时要重新推导哪些边沿

**taps = [2, 10, 11, 17, 31]**


**00:35:04** 源码还提供了另一种控制器，切换到这种延迟控制以后，存储体不再生成副本位线。<br>
The source offers a delay-based controller. Selecting it removes replica bitlines from the bank.


**00:35:10** 这时门控时钟送入一串反相器，从不同级数引出信号，这些引出点叫作抽头。<br>
A gated clock drives a chain of inverters. Signals taken from different stages are called taps.


**00:35:17** 屏幕上五个数字是这个版本的默认抽头级数，每一级的实际时间还取决于负载和工况。<br>
The five numbers are this version's default tap indices. Each stage delay still depends on loading and operating conditions.


**00:35:24** 设计者把不同抽头的信号通过逻辑门组合，形成预充、字线和读写所需的脉冲。<br>
Logic gates combine the tap signals to generate pulses for precharge, wordlines and read/write control.


**00:35:31** 例如字线使能由片选和内部脉冲共同控制，已经不能直接照搬前面那张时序图。<br>
For example, chip select and an internal pulse now control wordline enable, so the previous timing diagram no longer applies directly.


**00:35:37** 源码里估算抽头级数的函数标明尚未完成，当前创建模块的流程直接采用配置值。<br>
The tap-sizing function is marked incomplete. The active module creation path uses configured values directly.


**00:35:44** 换了阵列组织或工艺之后，重新测两种边沿、预充恢复和写入窗口，才能比较这两种方案。<br>
After changing the organization or technology, remeasure both edges, precharge recovery and the write window before comparing controllers.


### 00:35:52   08.06   练习，旧反馈没清零会怎样

**w_en = we & !R & B**


**00:35:52** 回到默认副本控制，保持时钟周期不变，只缩短高电平时间，先预测哪里会出问题。<br>
Return to default replica control. Keep the period fixed, shorten only the high phase, and predict what could fail.


**00:35:59** 假设下个低电平阶段已经开始，上一拍留下的高反馈却还没来得及清零。<br>
Suppose the next low phase has begun while high feedback from the previous cycle has yet to reset.


**00:36:05** 如果这次是读，读命令、低电平阶段和旧反馈同时成立，感放可能过早开启。<br>
On a read, the command, low phase and stale feedback coincide, so the sense amp may turn on too early.


**00:36:11** 如果这次是写，反相反馈仍然为低，写驱动的开启会被推迟，甚至丢掉整个脉冲。<br>
On a write, inverted feedback remains low. The write pulse can start late or disappear entirely.


**00:36:18** 因此即使把低电平阶段拉得更长，给数据留出更多时间，也可能让操作失败。<br>
Lengthening the low phase to give data more time can therefore still cause a failure.


**00:36:24** 验证时逐步改变占空比，同时记录反馈及其反相信号、局部预充、字线和读写使能。<br>
Sweep duty cycle while recording feedback and its complement, local precharge, wordlines and read/write enables.


**00:36:31** 最后补测上电首次访问和长时间空闲后的恢复，这两种情况要重新确认反馈初态。<br>
Also test the first access after power-up and after a long idle interval. Recheck the initial feedback state in both cases.


## 00:36:39   09  读时序的两侧裕量

Read timing at the near and far corners


### 00:36:42   09.01   同一发令时刻，两条不同的路

**N  左下角     F  右上角**


**00:36:42** 回到开场那个故障，为什么同一条读命令，偏偏右上角容易出错？<br>
Back to our opening failure. Why might the same read command fail in the upper right?


**00:36:47** 把控制器到字线、单元到感放、使能到感放，画成三条独立路径。<br>
Trace three paths separately, from control to wordline, cell to sense amp, and enable to sense amp.


**00:36:53** 字线从左边进来，位线从下方接到读写外围，角落的距离由此得名。<br>
Wordlines enter from the left and bitlines meet the periphery below. This defines near and far.


**00:36:58** 我们把左下和右上两次独立访问叠放比较，单口每次只选一行。<br>
We overlay two separate accesses, lower left and upper right. The single port selects one row at a time.


**00:37:04** 这两处选用不同感放。如果只换同一列的行，两条数据路径共享同一个本地使能。<br>
These corners use different amplifiers. Two rows in one column share a local sense enable.


**00:37:10** 接下来的数字是无量纲教学时间，暂时固定公共控制，专门看分发差异。<br>
We use dimensionless teaching units and hold the common control fixed to isolate distribution effects.


**00:37:16** 真实设计要让副本路径也跟着工艺、地址和工作条件一起变化。<br>
In a real design, let the replica path vary with process, address and operating conditions too.


### 00:37:22   09.02   把公共波形追到局部引脚

**WL skew = 130 − 118 = 12 u**


**00:37:22** 以时钟上升沿为零点，下降沿在一百，控制器到一百一十二发出字线使能。<br>
Set the rising clock edge to zero. The clock falls at 100 and the controller issues wordline enable at 112.


**00:37:28** 过了门控、驱动和金属连线，近端单元的字线到一百一十八才开。<br>
After gating, driving and interconnect, the near cell sees an active wordline at 118.


**00:37:33** 远端到一百三十才开，从公共控制起算，两条分发延迟分别是六和十八。<br>
The far cell turns on at 130. The two delays from the common control are 6 and 18.


**00:37:39** 如果在控制器引脚放探针，就会把这十二个单位的差异整个漏掉。<br>
Probing only the controller pin would hide all 12 units of skew.


**00:37:45** 再看下半张图，控制器在一百七十一发出感放使能，近端收到时是一百七十五。<br>
Below, sense enable leaves the controller at 171 and reaches the near amplifier at 175.


**00:37:51** 远端收到时是一百八十一。感放开得晚一些，能不能正好补偿字线的迟到？<br>
It reaches the far amplifier at 181. Can that later enable fully offset the wordline delay?


**00:37:57** 还缺一项测量，就是数据究竟什么时候在感放的输入端准备好。<br>
One measurement is still missing. When is the data ready at the amplifier input?


### 00:38:03   09.03   感放需要多大的输入差分

**Mᵥ = ΔV signed − ΔV required**


**00:38:03** 读零时如果左位线下降，就拿右侧电压减去左侧电压，定义为正向差分。<br>
For a zero with the left bitline falling, define the signed differential as right minus left.


**00:38:09** 读一时把顺序倒过来。直接取绝对值，会把方向完全相反的错误也判成通过。<br>
Reverse the subtraction for a one. Absolute value would let a large wrong-way signal pass.


**00:38:15** 取样点放在列选择器之后，才能计入开关电阻、寄生电容和电荷分享。<br>
Sample after the column mux to include switch resistance, parasitic capacitance and charge sharing.


**00:38:21** 图上把需要的差分定为一，曲线只表示相对大小，一并不代表一伏。<br>
The required differential is normalized to one. The vertical scale is relative, not volts.


**00:38:27** 实际门限要在指定共模、输入斜率和再生时限下，扫感放失调和噪声。<br>
To find a real threshold, sweep offset and noise at the intended common mode, input slew and resolve time.


**00:38:33** 在这个例子里，近端一百四十五达标，远端一百六十一才达标，相差十六。<br>
Here the near signal reaches threshold at 145 and the far signal at 161, a gap of 16.


**00:38:38** 如果有耦合尖峰，要确认差分在判决窗口里持续合格，不能只认第一次越线。<br>
With coupling spikes, check that the signal stays valid during sensing. A first crossing can mislead.


### 00:38:45   09.04   算清过早开启的风险

**M = tSAE − tready − 4 − 2**


**00:38:45** 现在从本地感放启动时刻，减掉本地差分就绪时刻，先看原始间隔。<br>
Subtract local data readiness from local sense enable to find the gross gap.


**00:38:51** 近端是一百七十五减一百四十五，得到三十。远端同样算，只有二十。<br>
Near gives 175 minus 145, or 30. Far gives only 20.


**00:38:57** 作为教学假设，感放需要四个单位的建立时间，再预留两个单位的不确定性。<br>
For illustration, allow four units of setup time and two more for uncertainty.


**00:39:03** 扣掉这六个单位，近端还剩二十四，远端只剩十四，这才是可用的提前量。<br>
After deducting six, the enable could move earlier by 24 units near and 14 far.


**00:39:10** 为什么差十个单位？数据慢了十六，使能只慢了六，两个变化方向相同。<br>
Why a ten-unit difference? Data is 16 later, while enable is only 6 later.


**00:39:16** 作差以后，六个单位得到抵消，另十个单位直接消耗原来的读裕量。<br>
Six units cancel in the subtraction. The remaining ten come directly out of the read margin.


**00:39:21** 建预算时，若门限已含某项失调，就要避免在额外不确定性里重复扣除。<br>
If the threshold already covers an offset, avoid deducting the same effect again as uncertainty.


### 00:39:28   09.05   再生和输出也要占时间

**167 ≤ tSAE,F ≤ 186**


**00:39:28** 感放开得越晚，输入差分可能越大，但留给输出翻转和驱动负载的时间越少。<br>
Enabling later can build a larger input signal, but leaves less time to drive the output load.


**00:39:34** 约定输出截止是一百九十八，近端一百八十五有效，远端一百九十三有效。<br>
With an output deadline of 198, the near output is valid at 185 and the far output at 193.


**00:39:40** 所以近端还能晚十三，远端只能晚五。刚才算的十四并不能随意拿来延后使能。<br>
Near has 13 units of late slack and far has only 5. The earlier 14 is not a budget for delaying enable.


**00:39:47** 远端从使能到有效输出花了十二，暂时假定这个时间不随使能位置变化。<br>
Far needs 12 units from enable to valid output. For this exercise we hold that interval fixed.


**00:39:52** 最晚允许时刻是一百九十八减十二，最早则是一百六十一加六。<br>
The latest allowed enable is 198 minus 12. The earliest is 161 plus 6.


**00:39:58** 在一百六十七到一百八十六之间，才同时满足这两个约束。<br>
Only the interval from 167 through 186 satisfies both bounds.


**00:40:03** 实际再生速度随初始差分变化，调完使能，必须重新测一次输出。<br>
Real regeneration depends on the initial differential. Measure output timing again after moving enable.


### 00:40:09   09.06   练习，数据再慢十五会怎样

**181 − 176 − 6 = −1 u**


**00:40:09** 暂停想一想。只让远端数据再慢十五个单位，控制不变，先坏的是哪条约束？<br>
Pause here. If only far data arrives 15 units later, which constraint fails first?


**00:40:15** 差分就绪变成一百七十六，加六之后，最早安全使能已经到了一百八十二。<br>
Data is now ready at 176. Add six and the earliest safe enable moves to 182.


**00:40:21** 原使能仍在一百八十一，提前裕量变为负一，说明这组预算没有满足。<br>
Enable is still at 181. Early margin is minus one, so the budget is violated.


**00:40:27** 这表明有判错风险，具体读出的值还要用瞬态仿真和失配样本确认。<br>
That flags a risk. Use transient simulation and mismatch samples to determine actual outcomes.


**00:40:33** 若局部使能能单独后调三，移到一百八十四，早侧就能留下两个单位。<br>
If local enable alone could move three units later to 184, early margin would recover to two.


**00:40:39** 保持输出路径十二不变，输出到一百九十六才有效，晚侧也只剩两个单位。<br>
With the same 12-unit output path, data would arrive at 196, leaving two on the late side too.


**00:40:45** 如果动的是公共延迟链，别忘了它还影响写驱动和预充。下面就来看写。<br>
Changing the shared delay chain also affects write drive and precharge. Let us examine writes next.


## 00:40:51   10  有效写窗和周期恢复

Effective write window and recovery


### 00:40:54   10.01   从写命令追到存储节点

**w_en = [108,172]   Δt = 64 u**


**00:40:54** 继续用同一套教学时间。这次给一个原来存一的单元写零，先把左位线拉低。<br>
Keep the same illustrative time scale. To write zero over a one, pull the left bitline low.


**00:41:00** 外部输入在规定的时钟沿采样，选中的字节允许驱动，其他字节要保护。<br>
Capture the inputs at the specified edge. Drive selected bytes and protect the rest.


**00:41:06** 控制器的写使能从一百零八持续到一百七十二，算出来脉宽是六十四。<br>
The controller asserts write enable from 108 to 172, giving a width of 64.


**00:41:12** 到了近端写驱动器，使能变成一百一十二到一百七十六，两条边都推迟了四。<br>
At the near driver, enable spans 112 to 176. Both edges moved by four.


**00:41:18** 远端写驱动器从一百一十八开到一百八十二。此时两处脉宽恰好相等。<br>
The far driver is on from 118 to 182. The two local widths happen to match here.


**00:41:23** 相等只是例子里的假设，布线和门的上升下降速度不同，也会造成脉冲压缩。<br>
Equal widths are an assumption. Different rise and fall delays in gates and wiring can shrink a pulse.


**00:41:30** 即便驱动脉宽完全一样，单元真正得到的写入时间依然可能不同。<br>
Even with identical driver widths, the cells can get different amounts of useful write time.


### 00:41:35   10.02   为什么要多画一条写支持

**条件 = 数据正确 + 选通 + 驱动充分**


**00:41:35** 驱动器打开时，远端位线的电压还要经过电阻和电容决定的过渡过程。<br>
When the driver turns on, the remote bitline still has to settle through its resistance and capacitance.


**00:41:41** 我们把单元脚上数据方向正确，而且电平和驱动条件够用的区间，叫作写支持。<br>
Write support is the interval when polarity, voltage levels and drive at the cell permit the write.


**00:41:47** 画成一条横带，表示一个条件在这段时间成立，实际位线电压仍然连续变化。<br>
A band marks when this condition holds. The bitline voltages themselves vary continuously.


**00:41:53** 近端从一百一十六到一百七十七满足条件，远端则从一百二十六到一百八十三。<br>
Near support lasts from 116 to 177. Far support lasts from 126 to 183.


**00:42:00** 两条带都比各自驱动使能多留一个单位，因为这里假设残余电荷可短暂维持条件。<br>
Both bands extend one unit past local enable because stored charge is assumed to sustain the condition briefly.


**00:42:06** 实际能维持多久，要看漏电、单元反向作用、列开关和邻线耦合。<br>
The actual duration depends on leakage, cell contention, mux state and neighboring transitions.


**00:42:12** 这个假设必须实测波形再定。光看位线一时还低，不能证明写入能力足够。<br>
Determine it from waveforms. A bitline that still reads low may lack adequate write strength.


### 00:42:19   10.03   用两个区间求有效写时间

**T = max(0, min(关) − max(开))**


**00:42:19** 写入还需要访问管导通，所以要把本地字线窗口和写支持窗口叠起来。<br>
Writing also requires the access devices to conduct. Overlay local wordline and write support.


**00:42:24** 起点取两个开始时刻中较晚的一个，因为这时两个条件才都成立。<br>
Use the later start, the first time both conditions hold.


**00:42:30** 终点取两个结束时刻中较早的一个，只要有一个条件消失，保证窗口就结束。<br>
Use the earlier end. As soon as either condition disappears the guaranteed interval ends.


**00:42:36** 近端字线从一百一十八开到二百一十八，和写支持相交，得到五十九。<br>
The near wordline is high from 118 to 218. Its overlap with write support is 59.


**00:42:42** 远端字线从一百三十开到二百三十，所以有效区间是一百三十到一百八十三。<br>
Far wordline is active from 130 to 230. The useful interval therefore runs from 130 to 183.


**00:42:48** 相减是五十三。把控制器的六十四直接套到远端，会高估十一个单位。<br>
That is 53. Using the controller width of 64 would overestimate the far window by 11.


**00:42:54** 如果终点早于起点，交集为空。中间若有毛刺，也不要把两段时间随意加起来。<br>
If the end precedes the start there is no overlap. Glitches can split the window into non-additive pieces.


### 00:43:01   10.04   写得进去，还要留得住

**59 − 40 = 19   /   53 − 43 = 10**


**00:43:01** 需要多长时间才写得进去？在相同电压、斜率和初态下逐步缩短写脉冲。<br>
How much time does the cell need? Shorten the pulse under the same voltage, slew and initial state.


**00:43:07** 把刚好写成功和刚好写失败的两点夹住，确认局部单调后再做二分。<br>
Bracket a passing and a failing pulse. Bisect only after checking local monotonicity.


**00:43:13** 用较保守的通过侧作临界需求，近端假设要四十，远端假设要四十三。<br>
Use the conservative passing side. Assume a requirement of 40 near and 43 far.


**00:43:19** 近端五十九减四十还剩十九，远端五十三减四十三只剩十。<br>
Near has 59 minus 40, or 19 left. Far has 53 minus 43, leaving just 10.


**00:43:24** 现在只把远端字线打开时刻推迟十一，写支持结束的时刻仍是一百八十三。<br>
Delay only the far wordline start by 11, keeping the write support end at 183.


**00:43:30** 写窗变成一百八十三减一百四十一，得到四十二，比需求少一个单位。<br>
The new width is 183 minus 141, or 42. That is one unit short.


**00:43:36** 这个反例给出了下一轮该扫的边沿。真正的成功还要看写完以后的状态。<br>
This failure points to the edge to sweep next. True success still requires inspecting the stored state.


### 00:43:42   10.05   最容易被截掉的写后尾窗

**230 − 183 = 47   /   230 − 182 = 48**


**00:43:42** 远端驱动使能在一百八十二关掉，但字线要到二百三十才关，中间还有四十八。<br>
Far driver enable falls at 182, but the wordline stays on until 230. That leaves 48 units.


**00:43:48** 如果改从写支持结束的一百八十三起算，尾窗是四十七。两个答案起点不同。<br>
Starting at the support end of 183 gives 47. The intervals use different reference events.


**00:43:55** 这段时间访问管还开着，两根位线可能逐渐被单元反向充放电。<br>
During this tail the access devices still conduct, and the cell can start driving the bitlines back.


**00:44:00** 如果内部节点刚刚越过交叉点，噪声或位线回弹可能把状态再推回去。<br>
If the internal nodes have just crossed, noise or bitline rebound may push them back.


**00:44:06** 所以仿真要跨过写驱动释放、字线关闭和下一次预充，最后再读同一地址。<br>
Simulate through driver release, wordline turnoff and the next precharge, then reread the address.


**00:44:12** 同时检查同一行没写的位，它们可能经历长时间的类似读取的扰动。<br>
Check unwritten bits on the same row too. They can experience an extended read-like disturb.


**00:44:18** 做写零和写一两套测试，避免器件失配或左右布线不对称被单一方向掩盖。<br>
Test both write polarities to expose mismatch and left-to-right routing asymmetry.


### 00:44:24   10.06   练习，五个单位的间隙够吗

**235 − 230 = 5 u**


**00:44:24** 最后把两拍接起来。最晚字线二百三十关，最早下一轮预充二百三十五开。<br>
Join two cycles. The latest wordline turns off at 230 and the earliest next precharge begins at 235.


**00:44:30** 两者只差五个单位。如果把预充提前六个单位，保守包络会出现一个单位重叠。<br>
The gap is five. Advancing precharge by six produces one unit of overlap in this conservative envelope.


**00:44:37** 这两个极值可能来自不同的列，所以先报警，再回到同一条位线做配对检查。<br>
The extremes may come from different columns. Flag the risk, then check paired events on the same bitline.


**00:44:43** 另一侧也要查，本轮预充最晚七十六结束，最早字线一百一十八开，相差四十二。<br>
Check the other side too. Precharge ends by 76 and the earliest wordline opens at 118, a gap of 42.


**00:44:50** 写门控在六十五恢复，下一访问在一百零四开始，恢复间隔是三十九。<br>
The write gate recovers at 65 and access starts at 104, leaving a recovery gap of 39.


**00:44:56** 即使三项间隔都为正，仍要测位线共模与残余差分，确认电荷确实补回来了。<br>
Even with all three gaps positive, measure bitline common mode and residual differential to verify recharge.


**00:45:02** 下一章用一个真的六管网表跑实验，看看改变位线负载以后，读出速度怎样变化。<br>
Next we simulate a six-transistor netlist and see how bitline loading changes read speed.


## 00:45:09   11  单元仿真和阵列验证

From transistor simulation to array verification


### 00:45:12   11.01   实验一，搭一张能复跑的测试台

**FreePDK45    1.0 V    27 °C**


**00:45:12** 这一章切换到有物理单位的电路仿真。图上的时间来自实际运行的单元测试台。<br>
We now switch to circuit simulation with physical units. The waveforms come from a cell testbench we ran.


**00:45:19** 采用仓库里四十五纳米教学工艺的标称晶体管模型，电源一伏，温度二十七摄氏度。<br>
We use the repository's nominal FreePDK45 models at one volt and 27 degrees Celsius.


**00:45:26** 六管单元直接引用原网表，两边各接一只等大的位线电容，先看五十飞法。<br>
We instantiate the original six-transistor cell. Put equal capacitors on both bitlines, starting at 50 femtofarads.


**00:45:32** 预充和写驱动用受控开关简化，导通电阻八十欧姆，这里没有接列复用和感放。<br>
Controlled switches with 80 ohms on-resistance model precharge and write drive. There is no mux or sense amplifier.


**00:45:38** 初始设定左节点为零，右节点为一。第一段拉高字线，观察读零时哪个位线下降。<br>
Initialize the left node to zero and the right to one. Raise the wordline first to see which bitline falls.


**00:45:45** 第二段把左位线拉高、右位线拉低，写入一。第三段重新预充后再读一次。<br>
Next drive the left bitline high and the right low to write one. Precharge again and read back in the third phase.


**00:45:51** 文件夹里的三份网表和波形表可以逐点核对。这个实验没有用整颗宏的版图寄生。<br>
Compare the three decks with the waveform tables sample by sample. The experiment excludes full-macro layout parasitics.


### 00:45:58   11.02   实验二，放大第一次读取

**t₀ = 820 ps     ΔV = BR − BL**


**00:45:58** 把第一次字线脉冲放大。它从八百皮秒开始上升，到八百四十皮秒升完。<br>
Zoom into the first pulse. The wordline rises from 800 to 840 picoseconds.


**00:46:04** 我们把一半电源电压的交点当作起跑线，所以计时从八百二十皮秒开始。<br>
Take the half-supply crossing as the reference. Timing starts at 820 picoseconds.


**00:46:10** 右位线还接近一伏，左位线通过访问管和下拉管放电，正向差分逐渐增大。<br>
The right bitline stays near one volt. The left discharges through access and pull-down devices, building a positive difference.


**00:46:16** 同时看左存储节点，读零时最高升到约一百四十毫伏，然后又回到低电平。<br>
The low storage node rises to about 140 millivolts during this read and then returns low.


**00:46:23** 我们规定一个便于比较的目标，先看两根位线相差一百毫伏要等多久。<br>
Use a convenient comparison target. How long does it take the bitlines to differ by 100 millivolts?


**00:46:28** 按一皮秒网格取第一个超过目标的点，五十飞法这一组等了六十五皮秒。<br>
On a one-picosecond grid, the first sample above target occurs after 65 picoseconds at 50 femtofarads.


**00:46:34** 这个门限是实验者选的。真实感放还要按失调和再生要求确定输入规范。<br>
We chose that threshold. Set a real sense amplifier specification using offset and regeneration requirements.


### 00:46:41   11.03   实验三，改变位线电容

**25 / 50 / 100 fF  →  36 / 65 / 122 ps**


**00:46:41** 保持模型、波形和电源都不变，把每根位线的电容改成二十五、五十和一百飞法。<br>
Keep models, waveforms and supply fixed. Set each bitline to 25, 50 and 100 femtofarads.


**00:46:47** 最小负载用三十六皮秒，中间一组用六十五，最大负载要一百二十二皮秒。<br>
The smallest load takes 36 picoseconds, the middle 65 and the largest 122.


**00:46:53** 这和电荷等于电容乘电压的直觉相符。相近的电流要搬走更多电荷，就需要时间。<br>
Charge equals capacitance times voltage. A similar current takes longer to move more charge.


**00:47:00** 时间没有严格翻倍，因为我们只改外加电容，器件自身电容和电流也会影响曲线。<br>
Time does not double exactly. We changed only the added load. Device capacitances and varying currents also matter.


**00:47:06** 反过来，统一在九百二十皮秒观察，三组差分约为三百一十六、一百六十一和八十一毫伏。<br>
At a common sample time of 920 picoseconds, the differences are about 316, 161 and 81 millivolts.


**00:47:14** 在这个时刻，前两组超过实验门限，第三组还没到。等到更晚，第三组也能越线。<br>
At that instant the first two exceed our threshold. The third reaches it later.


**00:47:21** 这就是固定使能配上不同数据路径可能出现的差别，尚不能由此断言某颗感放一定判错。<br>
This shows how fixed enable can meet different data paths. It does not prove an actual amplifier would misread.


### 00:47:29   11.04   实验四，写完以后再检查

**写 1  →  释放驱动  →  保持  →  重读**


**00:47:29** 回到五十飞法，第二段在字线开启前先把右位线拉低，给写一创造条件。<br>
Return to 50 femtofarads. In phase two, pull the right bitline low before wordline assertion to prepare a write of one.


**00:47:35** 字线接通后，右节点下降，左节点开始上升，交叉耦合把两边推向相反电平。<br>
When the wordline conducts, the right node falls and the left rises. Feedback drives them toward opposite rails.


**00:47:41** 注意这里是写驱动先释放，字线稍后才关闭，两个节点在这期间没有翻回去。<br>
Write drive releases first. The wordline turns off later. The nodes do not flip back during this interval.


**00:47:48** 三点六纳秒检查，左节点已经接近一伏。如果只看到交叉点就停，得不到这个证据。<br>
At 3.6 nanoseconds the left node is near one volt. A simulation ending at the crossing would miss that evidence.


**00:47:54** 重读时下降的换成右位线。四点二二纳秒，左减右约为一百六十一毫伏。<br>
On reread the right bitline falls instead. At 4.22 nanoseconds left minus right is about 161 millivolts.


**00:48:01** 到五纳秒，左存储节点仍是高电平，这组激励下的写入和短时保持通过。<br>
At five nanoseconds the left node remains high. This stimulus passes the write and short retention checks.


**00:48:06** 反向写入、长时间保持、低压和随机失配要另开测试，不能从这一次外推。<br>
Run separate tests for the reverse write, long retention, low supply and mismatch. One trial cannot cover them.


### 00:48:13   11.05   把单元的通过条件升到阵列

**参考模型逐地址比对 + 局部探针**


**00:48:13** 扩展到阵列，先给每个地址建一份参考数据。写时仅更新掩码允许的位。<br>
For an array, maintain reference data for every address. Update only enabled bits on writes.


**00:48:19** 每次读按输出有效时间去比较，未初始化的位要有单独标记，别把未知当成零。<br>
Compare reads at the valid time. Track uninitialized bits separately instead of treating unknowns as zero.


**00:48:26** 按全零、全一、棋盘格和反棋盘格填充，验证同一位在不同邻居下的表现。<br>
Fill zeros, ones, checkerboard and inverse checkerboard to expose neighbor-dependent behavior.


**00:48:32** 同一行连续换列，检查列选择残留。保持同一列换行，再查位线恢复和半选干扰。<br>
Switch columns in one row to probe residual selection. Change rows in one column to check recovery and half-select disturb.


**00:48:39** 让读写紧挨着切换，再插入空闲，覆盖连续访问和重新启动两种边界。<br>
Alternate back-to-back reads and writes, then insert idle cycles to cover both sustained operation and restart.


**00:48:45** 第一次失败时，保存前几拍指令、随机种子、地址和局部波形，避免后面错误淹没根因。<br>
On first failure, save recent operations, seed, address and local traces before cascading errors obscure the cause.


**00:48:52** 大规模行为回归适合找协议问题，关键模拟窗口则要回到晶体管网表和寄生网表验证。<br>
Use large behavioral regressions for protocol bugs. Verify critical analog windows on transistor and extracted netlists.


### 00:49:00   11.06   练习，怎样缩小故障范围

**控制变量，每轮只改变一项**


**00:49:00** 给你一个现象，只有从写零紧接着切换到读一，顶部几行才偶尔出错。<br>
Suppose only a write-zero followed immediately by a read-one sometimes fails on the top rows.


**00:49:05** 先让同一列的底行和顶行读同一份数据，共享感放，比较两次输入差分。<br>
Read identical data from bottom and top rows in the same column. Compare inputs to their shared amplifier.


**00:49:11** 假如差分差异明显，再量局部字线到达，分开字线启动晚和位线发展慢两个因素。<br>
If the signals differ, measure local wordline timing to separate a late launch from slow bitline development.


**00:49:18** 保持同一行换到不同感放，观察使能偏差、列开关和局部供电。<br>
Stay on the same row but select a different amplifier. Inspect enable skew, mux devices and local supply.


**00:49:23** 再把写零改成写一，或插入空闲。如果故障消失，就优先查恢复和上一拍残余。<br>
Change the previous write to one or insert idle time. If failure disappears, prioritize recovery and residual charge.


**00:49:30** 每一步都保留原来会失败的对照组。现象消失能缩小范围，不能单独证明唯一根因。<br>
Keep the failing control case at every step. Removing a symptom narrows the search but cannot prove a unique cause.


**00:49:37** 接下来要把验证过的外部边界交给数字工具，这就进入时序库表征。<br>
We now need to communicate verified external boundaries to digital tools. That calls for library characterization.


## 00:49:43   12  快速而准确地生成 Liberty

Characterizing an SRAM for Liberty


### 00:49:46   12.01   从版图到时序库，中间测了什么

**GDS → RC → SPICE → .lib**


**00:49:46** 做完版图以后，数字设计同事需要知道一个问题，换个负载，输出还来得及吗？<br>
After layout the digital team wants to know whether the output will still arrive on time under a different load.


**00:49:52** 寄生提取得到带电阻电容的电路网表，单靠几何形状没法直接回答这个问题。<br>
Parasitic extraction gives a netlist with resistance and capacitance. Geometry alone cannot answer that question.


**00:49:58** 要给电路加时钟、地址和数据，在目标工艺、电压和温度下重复读写。<br>
Apply clock, addresses and data. Exercise reads and writes at the specified process, voltage and temperature.


**00:50:04** 把输入条件和测到的输出延迟、转换时间、约束与能量整理成库模型。<br>
Collect measured output delay, transition time, constraints and energy as functions of the input conditions.


**00:50:10** 时序弧描述一个参考引脚的事件怎样关联到另一个引脚，并注明在哪种模式下有效。<br>
A timing arc relates an event on a reference pin to another pin and specifies when the relationship applies.


**00:50:17** 数字工具通过插值估计外部行为，内部读扰和写后保持仍由专门的验证报告说明。<br>
Digital tools interpolate the external behavior. Dedicated reports still cover internal disturb and retention.


**00:50:23** 固定版本的编译器默认走解析估算，选择电路仿真模式后，还要确认真正读入的网表。<br>
The pinned compiler defaults to analytical estimates. Even in simulation mode, verify the actual netlist.


### 00:50:30   12.02   怎样定义一条可复测的读弧

**tCQ = tDOUT,50% − tCLK↓,50%**


**00:50:30** 先把读操作的参考沿说清楚。这个案例用上升沿采样输入，下降沿关联读出。<br>
First define the edge. In this example inputs are captured on the rising edge and readout relates to the falling edge.


**00:50:37** 假定延迟用两端百分之五十电平的交点相减，输出斜率用百分之二十到八十的时间。<br>
Suppose delay uses the two 50 percent crossings and output transition time uses the 20 to 80 percent interval.


**00:50:43** 下降转换就从八十量到二十。阈值必须和库里声明的百分比一致。<br>
For falling transitions measure from 80 to 20. Match the thresholds declared in the library.


**00:50:48** 先写两个地址，一个存零，一个存一，交替读取，才能明确激发两个方向。<br>
Write a zero and a one to different addresses. Alternate reads to exercise both output directions.


**00:50:55** 若输出级存在预充或短脉冲，要屏蔽错误周期的交点，同时保留真正的毛刺检查。<br>
For pulsed or precharged outputs, exclude unrelated crossings and run a separate glitch check.


**00:51:02** 时间窗里没找到目标翻转，要标记失败并保存波形。填零会让工具误认为路径极快。<br>
A missing target transition is a failure. Save the waveform. A zero entry would suggest an impossibly fast path.


**00:51:09** 每条记录都带上地址、位号、初始数据和测量边沿，这样才能回查异常表项。<br>
Tag each record with address, bit, initial data and reference edge so outliers can be traced.


### 00:51:16   12.03   用四个角手算一次二维插值

**中心预测 = (80 + 100 + 90 + 130) / 4**


**00:51:16** 对一条时钟到输出的读弧，横轴可以放输出负载，纵轴放输入时钟的转换时间。<br>
For a clock-to-output read arc, put output load horizontally and clock transition time vertically.


**00:51:22** 每个交点都跑一次相同功能的操作。图上这四个数字是假设的延迟，单位皮秒。<br>
Run the same operation at each grid point. The four illustrative delays are in picoseconds.


**00:51:29** 如果待查条件恰好落在两根轴的正中间，双线性插值就等于四个角的平均数。<br>
At the midpoint of both axes, bilinear interpolation is simply the mean of the four corners.


**00:51:35** 八十、一百、九十、一百三十，相加除以四，预测值为一百皮秒。<br>
Average 80, 100, 90 and 130. The prediction is 100 picoseconds.


**00:51:41** 假设另跑中心点得到一百零八皮秒，预测就乐观了八皮秒，相对误差约百分之七点四。<br>
Suppose a separate midpoint run gives 108 picoseconds. The estimate is optimistic by 8, or about 7.4 percent.


**00:51:48** 如果误差预算只有百分之三，那就在这个区域加点，尤其关注曲率较大的方向。<br>
With a three percent budget, refine this region, especially along the direction of higher curvature.


**00:51:54** 加进去的点已经参加拟合，下一次验收要再挑一些没参加建表的条件。<br>
Once those points join the grid, choose fresh holdout conditions for the next check.


### 00:52:00   12.04   建立保持要搜索哪个边界

**120 → 60 → 30 → 15 → 7.5 ps**


**00:52:00** 现在换成地址建立时间。固定时钟上升沿，让地址翻转一步步逼近这个沿。<br>
For address setup, hold the rising clock edge fixed and move the address transition toward it.


**00:52:06** 选择两个存了相反数据的地址，才能从读数识别究竟锁存了哪一个地址。<br>
Use two addresses containing opposite data so the output reveals which address was captured.


**00:52:12** 先规定功能正确、输出延迟劣化可接受、内部没有误写，然后找一个通过和一个失败点。<br>
Require correct data, acceptable delay degradation and no unintended writes. Find one pass and one fail.


**00:52:19** 假设边界附近单调，起始区间宽一百二十皮秒，二分四轮还剩七点五皮秒。<br>
Assuming local monotonicity, four bisections reduce a 120-picosecond span to 7.5 picoseconds.


**00:52:25** 按绝对时间精度停止，保留通过侧。保持时间则从沿后改变数据，检查原状态有没有被破坏。<br>
Stop at an absolute tolerance and keep the passing side. For hold, move data after the edge and check the captured value.


**00:52:33** 时钟和被测输入的转换时间分别扫描，测建立时给足保持，测保持时给足建立。<br>
Sweep clock and data transition times independently. Leave ample hold for setup tests and ample setup for hold tests.


**00:52:39** 最后在两者同时接近边界的地方复测，数据、地址、片选和掩码都要覆盖。<br>
Retest near both limits together. Cover data, address, chip select and mask pins.


### 00:52:46   12.05   能量积分为什么要跨完整周期

**E = ∫ VDD × Iin dt − Eidle**


**00:52:46** 功耗表先统一符号，电流以流入宏为正，多路电源把各自电压乘电流再加起来。<br>
Use current into the macro as positive. Sum voltage times current over all supply rails.


**00:52:53** 从一次预充前到下一次相同状态，积分得到该操作窗口里电源提供的总能量。<br>
Integrate from before precharge to the next equivalent state to get the total energy drawn during the operation.


**00:52:59** 若只积分感放工作的那一小段，下一拍补回位线电荷的代价就丢了。<br>
Integrating only while sensing misses the energy needed to recharge bitlines.


**00:53:04** 举个算例，一伏电源在两纳秒内平均供电半毫安，总能量就是一皮焦。<br>
For example, one volt at an average half milliampere for two nanoseconds supplies one picojoule.


**00:53:10** 同一窗口的待机基线若是零点二皮焦，按这个定义，增量能量为零点八皮焦。<br>
If the matched idle baseline is 0.2 picojoule, incremental energy under this definition is 0.8 picojoule.


**00:53:16** 再核对工具是否另算输出负载的充放电，防止把同一份能量计入两次。<br>
Check whether the consumer accounts for output load energy separately to prevent double counting.


**00:53:22** 把读写、翻转率、掩码和空闲模式拆开，单次能量乘每秒事件数，才得到对应平均功率。<br>
Separate read, write, toggling, mask and idle conditions. Multiply energy by events per second for average power.


### 00:53:30   12.06   源码审计，哪些表项需要复核

**OpenRAM 1.2.50   /   源码探查**


**00:53:30** 来看固定版本的源码审计。我们给原方法送入不同的标记值，观察它把值送到哪里。<br>
In this pinned-code audit we pass distinct sentinels into the original methods and trace where the values go.


**00:53:37** 这种测试能揭示程序行为，标记数字没有电路单位。首先，默认仿真探针只挑一处地址和最高数据位。<br>
Sentinels reveal software behavior and have no circuit units. The simulation path probes one address and the top data bit.


**00:53:45** 第二，在同一个库对象里，建立保持结果可能跨工艺角复用，而且被测对象是独立触发器。<br>
Second, setup and hold results can be reused across corners in one library object, and the target is a standalone flip-flop.


**00:53:52** 第三，延迟代码里有一段把下降值复制到上升值，两列相等需要追查原始输出事件。<br>
Third, a delay routine copies falling results to rising results. Trace equal columns back to the raw output events.


**00:53:59** 第四，打开寄生提取又保留裁剪时，实际激励可能引入重新生成的原理图网表。<br>
Fourth, enabling extraction while retaining trimming can bring a regenerated schematic netlist into the stimulus.


**00:54:05** 所以做全寄生对照时，先关闭裁剪，再逐项核对包含文件的路径和内容摘要。<br>
Disable trimming for a full parasitic reference. Verify the path and content hash of each included file.


**00:54:11** 这些观察限定在当前固定版本。换了版本或工艺覆盖，就应该重跑探查脚本。<br>
These observations apply to the pinned version. Rerun the probes after changing version or technology overrides.


### 00:54:19   12.07   并行、缓存和裁剪怎样配合

**3 × 3 × 3 = 27    /    默认例子 7**


**00:54:19** 每个维度各取三种工艺、电压和温度，全组合是二十七个点。<br>
Three choices each for process, voltage and temperature give 27 combinations.


**00:54:24** 仓库的探查例子里，默认选择典型点再分别改变一个维度，总共只有七个点。<br>
In our audit the default picks nominal plus single-axis variations, giving only seven points.


**00:54:30** 先显式列出需要的组合，再把互相独立的工作分给不同进程，各用独立目录和日志。<br>
List required combinations explicitly. Dispatch independent jobs to processes with separate directories and logs.


**00:54:37** 同一个版图和提取条件下复用网表，修改模型、激励、位置或仿真设置就更新缓存键。<br>
Reuse extraction for a fixed layout and RC condition. Change the cache key for model, stimulus, site or simulator changes.


**00:54:44** 简化阵列时保留被测单元、真实分布负载、关键耦合、副本列和控制扇出。<br>
In a reduced array, keep the probed cell, distributed load, critical coupling, replica column and control fanout.


**00:54:51** 用完整网表复算一批边界点，分别比较延迟、能量和裕量，别只补一个漏电差值。<br>
Recheck boundary points on the full netlist. Compare delay, energy and margin separately, beyond leakage correction.


**00:54:57** 最后让目标工具读库，对照手算的路径和单位，检查模型在真实使用条件下有没有外插。<br>
Read the library in the target tool. Cross-check a path and its units by hand, and look for extrapolation.


### 00:55:05   12.08   练习，九个网格点够用吗

**7 × 9 × 2 × 4 = 504**


**00:55:05** 假定七个工艺条件，三乘三的斜率和负载网格，两种翻转方向，四个候选位置。<br>
Assume seven corners, a three-by-three slew and load grid, two transition directions and four candidate sites.


**00:55:12** 如果每个组合独立跑一次读出，合计五百零四次，还没有计入建立保持的搜索。<br>
One read per combination makes 504 runs, before any setup or hold search.


**00:55:18** 改成五乘五会增加到一千四百次。能否先做九点，再决定哪里值得加密？<br>
A five-by-five grid raises this to 1,400. Can nine initial points guide refinement?


**00:55:24** 可以，但至少要在网格内部另取样，保留最坏的乐观误差，并检查不同地址和方向。<br>
Yes, provided you sample off-grid, retain the worst optimistic error, and check other addresses and polarities.


**00:55:31** 再单独改变时钟高低脉宽，因为最小周期除以二无法覆盖占空比偏移。<br>
Sweep high and low clock widths separately. Half the minimum period misses duty-cycle distortion.


**00:55:37** 某点没读对就记录功能失败，不能用附近的成功延迟把表格补满。<br>
Record a functional failure if a point misreads. Never fill the hole from a nearby passing delay.


**00:55:42** 下一章把视野从一条能用的路径扩大到整片阵列，看看极小失效概率怎样影响良率。<br>
Next we move from one working path to the entire array and see how rare failures affect yield.


## 00:55:49   13  从工艺波动到整阵列良率

From variation to array yield


### 00:55:52   13.01   为什么典型角通过还不够

**同一片上，公共偏移与局部失配并存**


**00:55:52** 同样的版图复制八千多次，为什么往往只有几个地址读不出来？<br>
Why might just a few addresses fail to read in over eight thousand copies of one layout?


**00:55:57** 先限定工作条件，工艺、电源电压和温度，合起来称为三类工况变量。<br>
Start with three operating variables, collectively called PVT, for process, voltage and temperature.


**00:56:03** 把工艺模型换到慢角，可以研究驱动整体变弱时，访问会慢多少。<br>
A slow process corner helps us study access delay when drive strength falls across the die.


**00:56:08** 可在同一片上，两个相邻晶体管也可能有不同的阈值电压。<br>
Two adjacent transistors on the same die can still have different threshold voltages.


**00:56:13** 这类局部失配会破坏存储单元的对称性，让两个写入方向难度不同。<br>
Local mismatch can unbalance a cell and make one write direction harder than the other.


**00:56:19** 如果某一列的许多行同时出错，就该检查这列共用的感放和选择开关。<br>
If many rows in one column fail together, inspect the sense amp and switches they share.


**00:56:25** 所以要同时保存失效坐标和数据极性，单看总数很容易错过线索。<br>
Keep failure coordinates and data polarity. A total count alone can hide these clues.


### 00:56:30   13.02   最低工作电压由谁决定

**Vmin = max(Vhold, Vread, Vwrite, …)**


**00:56:30** 逐步降低供电，先出现的故障可能只是输出赶不上采样沿。<br>
As supply falls, the first failure may simply be an output that misses the sampling edge.


**00:56:35** 延长周期再读一次，如果数据仍然正确，优先排查访问速度。<br>
Read again with a longer cycle. If the data is intact, investigate access speed first.


**00:56:41** 若读过一次之后，恢复正常电压也读不回原值，就要排查破坏性读扰。<br>
If restoring voltage after a read cannot recover the value, check for destructive read disturb.


**00:56:46** 另外两组实验分别测低压写入后能否读回，以及静置后能否保持。<br>
Two more tests check readback after a low-voltage write and retention after an idle period.


**00:56:52** 在通过区间连续的前提下，各项最低通过电压中，最高的一项限制整机。<br>
For contiguous pass ranges, the highest minimum passing voltage sets the overall limit.


**00:56:58** 这个数还要附上周期、温度、数据背景和目标良率，才有可比性。<br>
To compare limits, also report the cycle time, temperature, data background and target yield.


**00:57:03** 长期偏置会让器件特性漂移，因此还要用老化模型复核寿命末期。<br>
Long-term bias can shift device characteristics. Recheck end of life with aging models.


### 00:57:09   13.03   在同一颗虚拟芯片上配对测量

**M = tSAE − tready − tguard**


**00:57:09** 回到右上角的远端读路径，数据和感放使能之间的时间差很关键。<br>
On the upper-right read path, the time gap between data and sense enable is critical.


**00:57:15** 假设温度变化让两条路径都多走了十个时间单位，它们的间隔就没变。<br>
If temperature adds ten time units to both paths, their separation stays the same.


**00:57:21** 如果只让数据晚十个单位，而使能保持不动，读裕量就少了十个单位。<br>
If only the data arrives ten units later, read margin falls by ten units.


**00:57:26** 两次变化对访问速度都有影响，对内部裕量的影响却很不一样。<br>
Both changes affect access speed, but they have very different effects on internal margin.


**00:57:31** 因此每次抽样要给控制和数据通路同一个全局工况，再加入局部变化。<br>
In each trial, use one global condition for both paths, then add local variation.


**00:57:37** 在这颗虚拟芯片上切换地址时，同一只感放的失调也要保持一致。<br>
When switching addresses on this virtual die, keep the same offset for each shared sense amp.


**00:57:42** 分别记录四角和结构边界的裕量，最后再求这一颗芯片的最小值。<br>
Record margins at corners and structural boundaries, then find this die’s minimum over those sites.


### 00:57:48   13.04   怎样设计一轮蒙特卡洛实验

**p = 失败样本数 / 有效样本数（估计）**


**00:57:48** 假设目标是预测一颗宏能否通过指定测试，那一次抽样就代表一颗宏。<br>
To predict whether a macro passes a test suite, let each sample represent one macro.


**00:57:54** 按工艺模型规定的联合分布取样，给这一颗宏固定一组器件参数。<br>
Sample from the joint distribution in the process model and fix this macro’s device parameters.


**00:57:59** 在同一组参数下，跑完约定的位置、操作和数据背景，取最差结果。<br>
With those parameters, test the specified sites, operations and backgrounds. Keep the worst result.


**00:58:05** 同一个单元连续读一百次，可以测累积干扰，却没有增加一百颗样片。<br>
Reading one cell a hundred times tests cumulative disturb. It does not add a hundred sample dies.


**00:58:11** 换随机种子生成下一颗宏，统计指定测试下有多少颗至少失败一次。<br>
Use a new seed for the next macro. Count how many macros fail at least once in the specified tests.


**00:58:17** 仿真不收敛要单独列出并复跑，直接删掉可能恰好删掉低裕量样本。<br>
Flag and rerun unconverged cases. Dropping them could selectively remove low-margin samples.


**00:58:22** 若公开模型缺少校准的失配参数，先报告参数敏感性，暂缓预测量产良率。<br>
If calibrated mismatch data is missing, report sensitivity and defer production yield predictions.


### 00:58:29   13.05   零次失败能证明多高的良率

**p95 = 1 − 0.05^(1/n) ≈ 3/n**


**00:58:29** 假设一万次独立同分布的试验全部通过，能断言失效率低于百万分之一吗？<br>
All ten thousand independent, identically distributed trials pass. Can we claim less than one failure per million?


**00:58:35** 先设每次失败的概率相同，连续全通过的概率就是单次通过概率的连乘。<br>
Assume a fixed failure probability. Multiply the individual pass probabilities to get the chance all pass.


**00:58:41** 把这个乘积设成百分之五，反解就得到百分之九十五的单侧置信上限。<br>
Set this product to five percent and solve for the one-sided 95 percent upper confidence bound.


**00:58:47** 一万次零失败，上限仍接近百万分之三百，离要求还差得很远。<br>
With ten thousand trials and no failures, the bound is still about three hundred per million.


**00:58:52** 图中的钟形曲线只是示意，真实尾部可能混有读扰和写失败等多种机制。<br>
The bell curve is illustrative. The real tail can mix read disturb, write failure and other modes.


**00:58:58** 重要性抽样让更多试验落在危险区域，再按原分布与抽样分布之比加权。<br>
Importance sampling favors risky regions, then weights by the original density over the sampling density.


**00:59:04** 还要检查有没有漏掉另一片失效区域，并用普通抽样能覆盖的条件交叉验证。<br>
Look for missed failure regions and cross-check at conditions ordinary sampling can cover.


### 00:59:10   13.06   容量如何放大单比特风险

**Y = (1 − p)^N ≈ exp(−Np)**


**00:59:10** 做一道估算题，假设每个数据位在出厂测试中失效的概率都是百万分之一。<br>
Suppose each data bit has a one-in-a-million chance of failing the production test.


**00:59:16** 暂时忽略外围故障和修复，所有位独立，并且要全部通过才算整块合格。<br>
Ignore periphery faults and repair. Assume independent bits and require all to pass.


**00:59:23** 我们前面的二百五十六个字，每个字三十二位，合起来是八千一百九十二位。<br>
Our example has 256 words of 32 bits each, giving 8,192 bits in total.


**00:59:29** 把单比特通过率连乘这么多次，整块通过率约为百分之九十九点一八。<br>
Raise the single-bit pass probability to this power. The array passes about 99.18 percent of the time.


**00:59:34** 如果扩到二的二十次方位，其他假设不动，整块通过率就只剩约百分之三十五。<br>
At two to the twentieth bits, the same assumptions give a pass rate of only about 35 percent.


**00:59:41** 这解释了为什么大容量设计特别在意小概率失效，也值得投入冗余修复。<br>
This is why large arrays are so sensitive to rare failures and may justify redundant repair.


**00:59:46** 有共享失效时，要在同一全局条件下评估联合通过率，再对条件分布求平均。<br>
With shared failures, evaluate joint yield at fixed global conditions, then average over those conditions.


## 00:59:54   14  存储器测试、修复与纠错

Memory testing, repair and error correction


### 00:59:57   14.01   测试序列如何暴露故障

**激发故障 → 保留差异 → 读出差异**


**00:59:57** 如果上电后只读一遍全零背景，卡在零的单元也会表现得完全正常。<br>
If we only read a zero background at startup, a cell stuck at zero will look perfectly healthy.


**01:00:02** 要找固定故障，分别写入零和一，再读回与期望值逐位比较。<br>
To find stuck-at faults, write both zero and one, then compare each bit against its expected value.


**01:00:07** 如果只有从零写一时失败，反向写入正常，还要考虑单向转换故障。<br>
If only the zero-to-one write fails, consider a unidirectional transition fault.


**01:00:13** 另一个可能性是地址别名，两个逻辑地址被译码到了同一个位置。<br>
Address aliasing can also occur when two logical addresses decode to the same location.


**01:00:18** 给这两个地址依次写入不同数据，再读第一个，就能观察到后写的影响。<br>
Write different values to the two addresses, then read the first to reveal the effect of the second write.


**01:00:24** 耦合故障更隐蔽，翻转一个单元，可能让另一个本来稳定的单元出错。<br>
Coupling faults are subtler. Toggling one cell may corrupt a different, previously stable cell.


**01:00:30** 测试时先设好受害单元的值，执行干扰操作，再去检查它有没有变化。<br>
Initialize the victim, apply the disturbing operation, then check whether the victim changed.


### 01:00:36   14.02   六趟走完 March C−

**N × (1 + 2 + 2 + 2 + 2 + 1) = 10N**


**01:00:36** 用四个一位地址演示六趟扫描，第一趟把地址零到三全部写零。<br>
Use four one-bit addresses for six passes of March C-minus. First, write zero to addresses zero through three.


**01:00:41** 第二趟从低往高，在每个地址先读零再写一，做完这一对操作才换地址。<br>
On the second pass, go upward. Read zero and write one at each address before advancing.


**01:00:47** 第三趟仍从低往高，先读一再写零，整趟做完应当回到全零。<br>
On the third pass, go upward again. Read one and write zero. The array should return to all zeros.


**01:00:52** 若二号地址不能从零变成一，第三趟读到这里就会第一次报错。<br>
If address two cannot rise from zero to one, its first mismatch appears on the third pass.


**01:00:58** 第四和第五趟从最高地址倒着走，分别重复读零写一和读一写零。<br>
Passes four and five go downward, repeating read-zero write-one, then read-one write-zero.


**01:01:03** 倒过来走，会交换两个地址被操作的先后关系，有助于暴露方向相关的耦合。<br>
Reversing the order swaps which address is touched first, exposing direction-dependent coupling.


**01:01:09** 最后一趟逐址读零，四个地址一共四十次操作，原先的数据已被覆盖。<br>
Finally read zero everywhere. Four addresses take forty operations, overwriting the original contents.


### 01:01:16   14.03   把算法做成片上自测试

**MBIST = 序列控制 + 激励 + 比较**


**01:01:16** 片上存储器自测试可以用状态机记录当前趟次，用计数器生成正反向地址。<br>
An MBIST controller can track the pass with a state machine and generate addresses with an up-down counter.


**01:01:22** 先让正常访问停下来，取得端口控制权，再切换到约定的测试时钟。<br>
Quiesce normal traffic, take ownership of the port, then switch to the specified test clock.


**01:01:28** 读请求发出后数据可能隔拍才回来，期望值、地址和有效标志都要同步延迟。<br>
Read data may arrive later. Delay the expected data, address and valid flag to match it.


**01:01:34** 否则比较器会把上一次的读数算到下一个地址上，整张故障图都会错位。<br>
Otherwise the comparator may attribute an earlier result to the next address, shifting the failure map.


**01:01:40** 每个地址若有三十二位，只写全零和全一，很难覆盖同一字内的某些耦合。<br>
With 32 bits per word, all-zero and all-one patterns can miss some coupling inside a word.


**01:01:46** 再加入交替位、反相背景与掩码写，按实际故障模型评估新增覆盖。<br>
Add alternating bits, complementary backgrounds and masked writes. Evaluate coverage against the fault model.


**01:01:52** 保留首个失败地址、位号、期望值和实测值，做修复还需要更完整的分布。<br>
Log the first failing address, bit, expected value and result. Repair may need a fuller fault map.


### 01:01:59   14.04   一条备行和一条备列怎样分配

**BIRA 选资源，BISR 执行修复**


**01:01:59** 来看三个坏点，第二行第三列、第二行第七列，还有第五行第七列。<br>
Consider three faults at row two column three, row two column seven, and row five column seven.


**01:02:04** 手上只有一条备行和一条备列，先换掉第五行，会留下什么问题？<br>
With just one spare row and one spare column, what goes wrong if we replace row five first?


**01:02:10** 第二行仍然横跨两个坏列，一条备列不够，明明可修的芯片反而被判废。<br>
Row two still has two bad columns. One spare column cannot cover both, rejecting a repairable die.


**01:02:16** 正确的一种分配是先换第二行，再换第七列，三个坏点就都被覆盖了。<br>
One valid allocation replaces row two and column seven, covering all three faults.


**01:02:22** 内建冗余分析负责寻找这样的分配，还要考虑备线所在的分区和可达范围。<br>
Built-in redundancy analysis finds such allocations, subject to spare locality and reachability.


**01:02:28** 自修复逻辑装载替换映射后，再跑一次测试，确认备线和重定向也能工作。<br>
After built-in self-repair loads the map, rerun the test to check the spares and redirection.


**01:02:34** 项目示例暴露了备用列写使能，完整的透明修复还需要地址映射与控制逻辑。<br>
Our example exposes a spare write enable. Transparent repair also needs address mapping and control logic.


### 01:02:41   14.05   四位数据如何纠一检二

**Hamming (7,4) + 总校验 = (8,4)**


**01:02:41** 把四个数据位放在第三、第五、第六和第七位，第一、第二和第四位用来校验。<br>
Put data at positions three, five, six and seven. Reserve positions one, two and four for parity.


**01:02:47** 位置号写成二进制，最低位为一的位置，都参加第一组偶校验。<br>
Write the indices in binary. Every position with a one in the low bit joins parity group one.


**01:02:52** 同理安排另外两组，把第八位留给全码字偶校验，下面假设最多错两位。<br>
Use the other two index bits for two more groups. Bit eight gives overall even parity. Assume at most two errors.


**01:02:58** 假如第五位翻转，第一和第四组校验失败，综合征按高位在前读成一零一。<br>
If bit five flips, checks one and four fail. The syndrome reads one-zero-one, high bit first.


**01:03:04** 此时总校验也出错，所以能定位并翻回第五位，恢复正确数据。<br>
Overall parity also fails, so the decoder can locate and flip back bit five to recover the data.


**01:03:10** 综合征为零而总校验失败时，错误只在第八位，原来的数据仍然正确。<br>
A zero syndrome with failed overall parity points to bit eight alone. The original data is intact.


**01:03:15** 如果综合征非零但总校验通过，应报告双错，盲目翻转反而会再添一错。<br>
A nonzero syndrome with good overall parity indicates two errors. Flipping another bit would add an error.


### 01:03:22   14.06   相邻两位翻转，如何救回数据

**两个码字各错一位，分别纠正**


**01:03:22** 最后考虑一次粒子扰动，它可能同时改变相邻两个单元存储的值。<br>
A single particle strike can upset two adjacent storage cells at once.


**01:03:28** 若它们恰好属于同一个纠错码字，刚才的编码能检测到，却无法保证恢复。<br>
If both belong to one codeword, our code detects the error but cannot guarantee recovery.


**01:03:34** 现在让相邻物理列轮流存放甲、乙两个码字的位，结果会怎样？<br>
What if adjacent physical columns alternate between bits of codewords A and B?


**01:03:39** 这次相邻双翻转就拆成两个单错，各自都能纠正，这就是位交织的作用。<br>
This adjacent double upset becomes two correctable single errors. That is the benefit of bit interleaving.


**01:03:45** 若扰动范围更大，或备用列改变了实际间距，就得重新检查物理映射。<br>
For wider upsets or repairs that change spacing, check the physical mapping again.


**01:03:51** 读出时只纠正送往处理器的数据，阵列里的错误仍可能留到下次访问。<br>
Correcting only the value sent to the processor may leave the original error in the array.


**01:03:57** 后台巡检可把纠正后的值写回，若中途发生正常写入，就要防止旧值覆盖新值。<br>
Background scrubbing writes corrected data back. Guard against overwriting a newer application write.


## 01:04:04   15  从宏集成到交付和硅后回标

From macro integration to release and silicon correlation


### 01:04:07   15.01   同一块存储器为何需要多份模型

**同一版本、同一接口、不同抽象层次**


**01:04:07** 交付一块存储器时，数字验证同事最先要问，在哪个时钟沿采样地址？<br>
When a memory is delivered, digital verification first asks which clock edge samples the address.


**01:04:13** 行为模型可以回答这个问题，还能约定未使能时的输出和掩码写入规则。<br>
The behavioral model answers that question and defines disabled outputs and masked-write behavior.


**01:04:19** 电路设计师则需要晶体管网表和器件模型，才能观察内部节点的电压。<br>
Circuit designers need transistor netlists and device models to observe internal node voltages.


**01:04:24** 布局布线需要的是外框、引脚形状和布线阻挡，这些信息放在物理抽象里。<br>
Place and route needs a physical abstract with the outline, pin shapes and routing obstructions.


**01:04:30** 到顶层版图合并时，再用完整的几何版图替换抽象占位，检查层号和单位。<br>
Top-level stream assembly uses full geometry in place of the abstract. Check layer numbers and units.


**01:04:36** 时序工具读取各工况的时序库，查询约束、输出延时、转换时间和功耗模型。<br>
Timing tools use corner libraries for constraints, output delay, transition time and power models.


**01:04:43** 随包的数据手册还要说明支持的操作模式、禁用组合和适用工作范围。<br>
An accompanying datasheet should specify supported modes, forbidden combinations and operating limits.


### 01:04:49   15.02   用一次掩码写核对端口契约

**WMASK[0] → DIN[7:0]**


**01:04:49** 在本项目的无备用列示例里，三十二位数据分四组，每个字节有一个写掩码。<br>
Our example without spare columns divides a 32-bit word into four bytes, each with a write mask.


**01:04:55** 先把整个字写成全一，然后把写入数据置零，只打开编号为零的掩码。<br>
Write all ones first. Then drive all zeros with only mask bit zero asserted.


**01:05:01** 片选和写控制都要拉低，在上升沿采样，行为模型会在下降沿更新存储内容。<br>
Assert both active-low control inputs at the rising edge. The model updates memory on the falling edge.


**01:05:07** 再读回来，最低八位应当全零，上面二十四位应当保持为一。<br>
On readback, the low eight bits should be zero and the upper twenty-four bits should remain one.


**01:05:12** 如果最高字节变了，先查封装层拼接顺序和总线下标，再去怀疑阵列。<br>
If the high byte changed, check wrapper concatenation and bus indices before suspecting the array.


**01:05:18** 把各视图展开成逐位引脚清单，检查重名、缺位、方向和电源引脚定义。<br>
Expand each view into a pin list. Check for duplicates, missing bits, direction and supply definitions.


**01:05:24** 带备用行列的示例甚至多出地址与数据位，直接混用两套模型会破坏接口约定。<br>
Our spare-enabled example even has extra address and data bits. Mixing these views breaks the contract.


### 01:05:31   15.03   半周期路径怎样做静态时序分析

**1.00 − 0.55 − 0.18 − 0.12 = 0.15 ns**


**01:05:31** 把门级网表、对应工况的时序库、时钟约束和互连寄生参数读入分析工具。<br>
Load the gate netlist, corner libraries, clock constraints and interconnect parasitics into the timing tool.


**01:05:37** 先看存储器输入端，确认地址和掩码的建立与保持检查都关联到上升沿。<br>
At the macro input, confirm that address and mask setup and hold checks reference the rising edge.


**01:05:43** 这里的读出弧关联下降沿，若下级在随后上升沿采样，可用时间是低电平宽度。<br>
Readout starts at the falling edge here. Capture at the next rising edge gives the clock’s low interval.


**01:05:50** 假设低电平一纳秒，暂时忽略时钟偏斜，宏的最大读出延迟是零点五五纳秒。<br>
Assume one nanosecond low, no clock skew and a maximum macro read delay of 0.55 nanoseconds.


**01:05:56** 连线再用零点一八纳秒，接收端建立和时钟不确定性共占零点一二纳秒。<br>
Wires take another 0.18 nanoseconds. Receiver setup and clock uncertainty cost 0.12 nanoseconds.


**01:06:02** 扣除这些预算，只剩零点一五纳秒，低电平再缩短零点二纳秒就会违例。<br>
That leaves only 0.15 nanoseconds. Shortening the low interval by 0.2 nanoseconds would violate setup.


**01:06:08** 保持检查要重选对应边沿和最短路径，还要分别查高低脉宽及未约束路径。<br>
For hold, use the proper edges and minimum-delay paths. Check both pulse widths and unconstrained paths too.


### 01:06:14   15.04   宏摆进芯片后再看一次版图

**验证信号可达、电源连通和边界规则**


**01:06:14** 假设一排数据引脚都在下沿，接收寄存器却在上方，连线就可能绕过整个宏。<br>
If all data pins face down and receiving registers sit above, wires may have to detour around the macro.


**01:06:21** 尝试合法的翻转或移动，再比较总线绕线、时钟插入延时和局部拥塞。<br>
Try a legal flip or move. Compare bus detours, clock insertion delay and local congestion.


**01:06:27** 宏之间要留走线通道，宽度由可用金属层、线距和需要穿过的信号数决定。<br>
Leave routing channels between macros. Their width depends on available layers, pitch and signal count.


**01:06:33** 重点放大引脚附近，检查能不能放下合法过孔，阻挡层有没有挡住唯一入口。<br>
Zoom in near pins. Check for legal via access and obstructions that block the only entry.


**01:06:40** 接着把宏的电源引脚连接到顶层电网，验证实际连通性和过孔承载能力。<br>
Connect supply pins to the top-level grid and verify electrical connectivity and via current capacity.


**01:06:45** 多个存储块同时翻转会加重瞬态压降，要把局部电压变化带回最差路径复核。<br>
Concurrent switching can deepen supply droop. Recheck critical paths at the resulting local voltages.


**01:06:52** 最后在合并版图上检查边界间距与网表一致性，避免遗漏相邻模块的影响。<br>
Finally check boundary spacing and netlist agreement on the merged layout to catch neighboring-block effects.


### 01:06:58   15.05   发布包怎样做到可追溯

**版本清单 + 验收记录 + 可复现配置**


**01:06:58** 交付前先冻结生成配置、源码版本、工艺包和提取规则，给这批文件统一编号。<br>
Freeze the generator configuration, source revision, process kit and extraction rules under one release ID.


**01:07:05** 清单逐项记录文件校验值、适用工况和依赖关系，避免新旧模型悄悄混用。<br>
Record file checksums, corners and dependencies in a manifest to catch accidental mixing of revisions.


**01:07:11** 验收报告给出设计规则、版图对原理图和寄生提取检查的输入、结果及例外项。<br>
Report inputs, results and exceptions for design-rule, layout-versus-schematic and extraction checks.


**01:07:17** 把内部读写裕量、外部时序模型误差和统计验证结果分开列明，各自附上范围。<br>
Report internal margins, timing model errors and statistical results separately, each with its scope.


**01:07:24** 让另一位工程师在干净环境里只用交付包和声明的依赖，跑一次最小集成样例。<br>
Ask a second engineer to test a minimal integration in a clean environment with just the package and listed tools.


**01:07:30** 若某个工况尚未验证，就在适用范围里明确排除，不能靠文件名暗示已经通过。<br>
Explicitly exclude unverified corners from the supported range. A filename cannot establish qualification.


**01:07:36** 更新版本时附上接口变化、需要重跑的检查和回退方法，方便使用方安全切换。<br>
For updates, document interface changes, checks to rerun and rollback steps for adopters.


### 01:07:44   15.06   硅后练习，慢一点就能读对吗

**固定背景和温度，扫描电压与频率**


**01:07:44** 假设拿到首批样片，在固定温度和相同数据背景下，逐点改变电压和频率。<br>
Suppose first silicon is available. Sweep voltage and frequency at a fixed temperature and data background.


**01:07:50** 每个点重复测试，把通过和失败区域画在电压与频率组成的二维图上。<br>
Repeat each test and plot pass and fail regions on a voltage-frequency shmoo plot.


**01:07:56** 看这个假想结果，低压快读失败，降频后读对，高压时两种速度都通过。<br>
In this example, a fast low-voltage read fails, slower reads recover, and both speeds pass at higher voltage.


**01:08:02** 现在能断定一定是感放开得太早吗？降频还改变了预充恢复和输出采样时间。<br>
Does this prove early sensing? A lower frequency also changes precharge recovery and output sampling time.


**01:08:08** 先单独移动外部采样沿，再调整占空比，并记录失败地址是否集中在远端。<br>
Shift the external sampling edge alone, then vary duty cycle. Check whether failures cluster at distant sites.


**01:08:14** 用实测电压和负载复现仿真条件，比较失效边界，再提出具体的模型修正。<br>
Rerun simulations at measured voltages and loads. Compare failure boundaries before proposing model changes.


**01:08:21** 最后保留另一批样片做独立复验，避免模型只对参与调参的芯片有效。<br>
Reserve another batch for independent validation so the revised model generalizes beyond calibration dies.


## 01:08:27   16  系统权衡与综合设计评审

System tradeoffs and final design review


### 01:08:30   16.01   四个存储体就有四倍带宽吗

**bank = word_address mod 4**


**01:08:30** 把存储器分成四个独立的单端口存储体，每个存储体每拍最多接受一个请求。<br>
Split memory into four independent single-port banks. Each bank accepts at most one request per cycle.


**01:08:36** 以字为单位编号，用地址除以四的余数选存储体，商作为内部地址。<br>
Number addresses by word. Divide by four, using the remainder as bank ID and the quotient as local address.


**01:08:41** 假设接口足够宽，同时请求零、一、二、三号字，四个存储体就能并行服务。<br>
With a wide enough interface, words zero, one, two and three can be served by different banks in parallel.


**01:08:48** 换成零、四、八、十二号字，余数全是零，四个请求就要排队。<br>
For words zero, four, eight and twelve, every remainder is zero, so all four requests must queue.


**01:08:54** 若矩阵每行正好四个字，按列取数恰好就会遇到这种冲突。<br>
A matrix with four words per row produces this conflict when read down a column.


**01:08:59** 试着在行尾填一个空字，行距变成五个字，连续四行就会落到不同存储体。<br>
Pad each row with one word. A stride of five now maps four successive rows to distinct banks.


**01:09:05** 这个例子多用了百分之二十五的空间，还要检查仲裁和返回总线能否跟上。<br>
This example uses 25 percent extra space. Check whether arbitration and the return bus can keep up.


### 01:09:12   16.02   如何搭建直接映射缓存

**32 = 22 + 6 + 4**


**01:09:12** 把一千零二十四字节的数据阵列做成直接映射缓存，规定每行十六字节。<br>
Build a direct-mapped cache from a 1,024-byte data array with sixteen bytes per line.


**01:09:18** 容量除以行大小，一共有六十四行，这里说的缓存行是逻辑上的数据块。<br>
Divide capacity by line size to get sixty-four lines. A cache line here means a logical data block.


**01:09:24** 假设处理器给出三十二位字节地址，最低四位负责在这一行里找字节。<br>
Assume a 32-bit byte address. The low four bits locate a byte within the line.


**01:09:29** 接下来六位选中六十四行之一，剩下的二十二位作为地址标记。<br>
The next six bits select one of 64 lines. The remaining 22 bits form the address tag.


**01:09:34** 只有这一行有效而且标记相等才算命中，否则就要发起缺失处理。<br>
A hit requires a valid line and a matching tag. Otherwise the cache must handle a miss.


**01:09:40** 若采用写回策略，被替换的行如果已经修改，还要把旧数据写回下一级。<br>
Under a write-back policy, a modified victim line must also be written back to the next level.


**01:09:46** 所以还要另算标记、有效位和脏位的开销，以及比较器占掉的时间。<br>
Budget separately for tags, valid bits and dirty bits, and account for comparator delay.


### 01:09:52   16.03   八路乘加每拍要读多少数据

**8 × (1 B + 1 B) = 16 B / cycle**


**01:09:52** 再把同一组存储体接到八路并行乘加器，每路每拍接收两个八位整数。<br>
Now feed eight parallel multiply-accumulate units. Each takes two eight-bit integers every cycle.


**01:09:58** 假设权重和输入都不复用，每拍就要读十六字节，暂时忽略结果写回。<br>
Without reusing weights or inputs, we need sixteen bytes of reads per cycle, ignoring result writes.


**01:10:04** 四个存储体各读一个三十二位的字，理论上刚好够，一次冲突就会让算力闲置。<br>
Four banks reading one 32-bit word each just meet that demand. A single conflict can leave compute units idle.


**01:10:10** 如果八路共享同一个输入值，可以只读取一次，再广播到八路。<br>
If all eight units share an input, read it once and broadcast it to every unit.


**01:10:15** 这时八个权重加一个输入，有效数据变成九字节，但实际总线按整字传输。<br>
Eight weights and one input now use nine useful bytes, but the bus transfers whole words.


**01:10:22** 若权重对齐紧密排列而输入单独取，至少需要三个字，也就是十二字节。<br>
With packed, aligned weights and a separate input fetch, at least three words or twelve bytes are needed.


**01:10:28** 下一步再把结果写回排到时间表里，逐拍检查单端口能否避免读写冲突。<br>
Next schedule result writes and check each cycle for read-write conflicts on the single ports.


### 01:10:34   16.04   休眠多久才抵得过唤醒开销

**t = 20 nJ / 2 mW = 10 μs**


**01:10:34** 空闲时可以先停时钟减少翻转，但单元仍然接着电源，漏电还在。<br>
Clock gating cuts idle switching, but powered cells still leak.


**01:10:40** 若设计支持低压保持，就能保留内容并减少漏电，唤醒时要等电压恢复。<br>
Low-voltage retention can preserve data and reduce leakage. Wake-up must wait for supply recovery.


**01:10:45** 彻底断电则要考虑数据丢失，脏缓存行需要提前写回，恢复后还要重新装入。<br>
Full power-off can lose data. Write back dirty cache lines first and reload data after wake-up.


**01:10:52** 做个假设，进入和退出休眠的额外能量合计二十纳焦，休眠期间节省两毫瓦。<br>
Suppose entering and leaving sleep costs twenty extra nanojoules and sleep saves two milliwatts.


**01:10:58** 能量除以节省的功率，得到十微秒，稳定休眠超过这个时间才有净节能。<br>
Divide energy by power saved. Steady sleep must exceed ten microseconds for a net saving.


**01:11:04** 即使能省电，唤醒延时也可能赶不上下一次请求，所以调度器要预留恢复时间。<br>
Even when sleep saves energy, wake-up latency may miss the next request. Reserve recovery time.


**01:11:11** 电源恢复的瞬间还要关注浪涌，单独测试首拍的预充、译码和数据保持。<br>
Watch for inrush as power returns. Test precharge, decoding and data retention on the first access.


### 01:11:17   16.05   动手把地址映射追到版图与仿真

**A = 255, D[31] → row 63, col 127**


**01:11:17** 实践时先运行仓库里的源码探查脚本，打开四选一列复用的地址映射表。<br>
Run the repository’s source probe and open the address map for four-to-one column multiplexing.


**01:11:23** 找到地址二百五十五的第三十一号数据位，核对核心行号六十三、列号一百二十七。<br>
Find data bit 31 at address 255. Verify core row 63 and column 127.


**01:11:30** 这只是逻辑位置，要得到真实坐标，还得确认镜像、边界单元和备用线。<br>
That is a logical position. Check mirroring, edge cells and spare lines to recover physical coordinates.


**01:11:36** 接着选定公开工艺包和相容的技术分支，核对列数限制，再生成网表和版图。<br>
Choose a public process kit and compatible branch. Check column constraints, then generate netlists and layout.


**01:11:42** 用版图工具做规则检查与寄生提取，用网表比较工具核对连接关系。<br>
Run layout rule checks and parasitic extraction. Use a netlist comparison tool to verify connectivity.


**01:11:48** 对同一组激励分别跑原理图与提取后仿真，测量字线、感放输入与本地使能。<br>
Apply identical stimuli before and after extraction. Measure wordlines, sense inputs and local enables.


**01:11:54** 项目已有的映射表可以直接核对，后面的版图和电路实验需要另行执行并留档。<br>
You can verify the existing map now. The physical and circuit experiments still need to be run and documented.


### 01:12:01   16.06   最后评审，能否把感放推迟六个单位

**读出截止 198，改后输出 199**


**01:12:01** 最后回到开头的问题，同一套控制信号，为什么只有远端单元会读错？<br>
Return to our opening question. Why might only distant cells fail under the same controller?


**01:12:07** 在教学时序图里，远端净读裕量还有十四个单位，输出却只比截止早五个单位。<br>
In the teaching diagram, far-end sensing has fourteen units of margin, but output has only five.


**01:12:13** 假设远端数据因布线额外晚到十五个单位，原来的净读裕量就变成负一。<br>
Suppose extra routing delays the far-end data by fifteen units. Net sensing margin falls to minus one.


**01:12:19** 有人建议把感放使能推迟六个单位，单看内部，负一加六确实恢复到正五。<br>
A proposed six-unit delay to sense enable takes the internal margin from minus one to plus five.


**01:12:25** 但假设再生和输出耗时不变，数据将在一百九十九才有效，比截止晚一个单位。<br>
With unchanged regeneration and output delay, data becomes valid at 199, missing the deadline by one unit.


**01:12:31** 所以这项改动暂时不能通过，先排查位线负载和列选路径，再复核控制与输出。<br>
Reject this change for now. Investigate bitline loading and column selection, then recheck control and output.


**01:12:38** 如果改的是共用副本延迟，还得重新检查写驱动释放、预充恢复和下次访问。<br>
If the shared replica delay changes, recheck write-driver release, precharge recovery and the next access.


**01:12:44** 评审结束时，请把每项结论对应到具体单元、测量窗口、工作条件和验证记录。<br>
Close the review by tying each conclusion to a cell, a measurement window, operating conditions and test records.
