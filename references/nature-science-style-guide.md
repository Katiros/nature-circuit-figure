# Nature、Nature Electronics 与 Science 电路图和时序图

## 官方制图资料

| 来源 | 栏宽与字版 | 交付 |
| --- | --- | --- |
| Nature 当前作者格式页 | 单栏 90 mm，双栏 180 mm，图版深度指导值 170 mm | 编辑可调整的矢量元素、克制的色彩和字版。[Nature Formatting guide](https://www.nature.com/nature/for-authors/formatting-guide) |
| Nature final artwork PDF 与 Springer Nature 通用 PDF | Nature PDF 为 89/183 mm。通用 PDF 的 Nature Research Journals 示例为 88/180 mm | 两份文档的定位和尺寸口径有差异，交稿按目标期刊和编辑来信。[Nature final artwork](https://www.nature.com/documents/nature-final-artwork.pdf) · [Springer Nature artwork guide](https://www.nature.com/documents/aj-artworkguidelines.pdf) |
| Nature Research Figure Guide | 正文图注字用 Arial/Helvetica 等无衬线字体，5–7 pt。分图字母用 8 pt、粗体、直立的小写 a、b、c，无括号 | RGB、可编辑文字和描边、可访问配色，避免把颜色作为唯一编码。指南推荐希腊字母用 Symbol 字体。示例 SVG 用 Arial/Helvetica 的 Unicode 字形以保留跨软件可编辑性。[Nature research figure specifications](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) |
| Nature Electronics | 初投稿允许 Word、PDF 或 TeX/LaTeX 的编译 PDF，并在录用阶段取得正式格式要求 | 文件尺寸、格式与该刊 AIP 指引和编辑要求核对。[Initial formatting](https://www.nature.com/natelectron/submission-guidelines/initial-formatting) · [Production process](https://www.nature.com/natelectron/submission-guidelines/production-process) |
| Science（AAAS） | 主刊作者入口与制图指南 PDF 本次读取受限。公开的独立汇总给出 57/121/184 mm 的一/二/三栏口径，Helvetica 约 7 pt（最低 5 pt）、粗体大写分图标识约 10 pt。投稿时核对当次主刊指引 | AAAS 的 Science Partner Journals PDF 是另一套流程，可核实 RGB、优先矢量与最终尺寸 300 DPI 的通用做法。[Science authors](https://www.science.org/content/page/instructions-authors) · [Science 制图 PDF](https://www.science.org/do/10.5555/page.2385607/full/author_prep_guide_2025-1752841600717.pdf) · [独立汇总](https://www.sciplot.org/blog/science-figure-requirements) · [AAAS Science Partner Journals 制图指南](https://spj.science.org/pb-assets/SPJ/CustomPages/Misc/SPJ_Figure_Preparation_Guide-1691522222.pdf) |

0.5–1.5 pt 是本 Skill 对设计稿的实用线宽区间。期刊文档与论文图例中使用的特定样式优先服从对应来源。默认示例按数字阅读优化，采用宽幅展示、舒展留白和可辨认标签。

## 论文读图记录

| 论文与位置 | 视觉和信息组织 |
| --- | --- |
| Liao 等，Nature Communications，IGZO 2T0C，图 1e、4a–c | 把写管、读管、存储节点和阵列导线抽象成单独电路图。测试图将偏置时序、存储节点衰减和读电流拆开呈现，直接标写入脉冲宽度和电压差。示例 1–2 借鉴这种分工，采用自建分立写/读位线拓扑和定性瞬态。[图 1](https://www.nature.com/articles/s41467-025-65925-3.pdf#page=3) · [图 4](https://www.nature.com/articles/s41467-025-65925-3.pdf#page=6) |
| Nature，Hybrid 2D–CMOS microchips，图 1b–c | 阵列视图交代交叉阵列，单元视图补足器件连接。读者先看到层级与共享总线，再读单元细节。[Nature 618, 57–62](https://www.nature.com/articles/s41586-023-05973-1) |
| Nature Electronics，Three-dimensional resistive RAM CIM，图 4 | 预充电、差分采样、比较器与输出的信号路径按功能解释。沿信号流组织电路，显式标出参考、电流方向与读出结果。[Nature Electronics 3D RRAM macro](https://www.nature.com/articles/s41928-022-00795-x) |
| Nature Electronics，Three-dimensional metal-oxide transistors | 氧化物沟道在器件层有材料和结构含义。本 Skill 的抽象电路沿用经典 MOS 括号轮廓，以文字或功能配色标识 IGZO TFT。[Nature Electronics oxide TFTs](https://www.nature.com/articles/s41928-024-01205-0) |
| Song 等，Science，图 1 | 以并列架构对比表达切片式与模拟交叉阵列的差异，省去与主要比较无关的寄存器和 DAC。使用这一抽象原则时，保留解释读出所依赖的引脚和参考节点。[Science 383, 903–910](https://doi.org/10.1126/science.adi9405) · [NSF 公开作者稿](https://par.nsf.gov/servlets/purl/10522054#page=1) |

## 本 Skill 的设计参数

| 元素 | 设计坐标 | 示例展示导出 |
| --- | --- | --- |
| 分图字母、短标题 | 8 pt 粗体、7–8.1 pt 粗体 | 约 10.7 pt、9.3–10.8 pt |
| 普通信号、器件标签与图例 | 基准 6–6.6 pt，描述性上下标约为主字号 78% | 主字号约 8–8.8 pt |
| 连线、符号、有效轨迹 | 0.7–0.9 pt 互连与符号，1.0–1.25 pt 轨迹 | 随导出等比缩放 |
| 辅助标线、圆角、节点 | 0.55–0.65 pt 参考线，3–4 pt 圆角，1.35 pt 节点半径 | 随导出等比缩放 |
| 主墨色、辅助字、对齐线 | #202D39、#526473、#87949E | 导线保留可辨认对比度，网格和结构退后 |
| 强调色 | 蓝 #17628E、橙 #A75224、青 #007C75、紫 #625185 | 蓝和橙用于关键路径或状态对照，参考线与背景低于迹线对比度 |
| 功能与时序底色 | 蓝灰 #EAF3F8、浅灰 #F2F5F7、浅青 #E9F4F1、浅紫 #F1EEF7 | 读出窗口可叠加 #DCD4EB，压差带用 #CDC0E0 |

- 对齐管脚、总线和并列面板。连接处使用节点圆点，跨越其他网络时用无节点交叉或桥线。信号方向由箭头表达，浅色面只用于提示功能区域。单元的 C_SN 是存储节点寄生电容，虚线极板配说明，维护 2T0C 的器件计数。
- 数字态保留短斜边，模拟态按真实采样或明确标注的示意模型生成。阶段色带、关键时刻虚线、横向时长箭头和纵向压差箭头以同一时间坐标对齐。数据状态使用蓝色实线和橙色虚线双重编码，重合段可以共享路径。
- 用原始矢量保留变量斜体、描述性下标正体、控制线缩写正体。例如 V_DD、I_read、C_SN；在电压差符号中仅 V 斜体。实际数据注明单位、测量条件和缩放方式。示例的 Time 轴和模拟幅度是定性说明。
- 相邻面板按共同的阅读方向、基线、符号和线型排布。避免标题挤压标注。先按目标展示大小检查整图，再放大检查下标、虚线、方波边沿、节点和符号。

## MOS 符号与引线

采用经典 IC 括号轮廓。未缩放时，18.9 pt 的连续沟道两端各有一道 5.4 pt 的直角折返，沟道长度与折返深度之比为 3.5∶1。源漏引脚从折返点沿共用主轴直线延伸，端子间距为 38 pt。平行栅极板长 18.4 pt，约为沟道的 97%，栅极板与沟道的中心线间距为 4.5 pt。符号默认统一使用 0.8 pt 线宽。可通过 `width` 让符号与相邻导线采用相同线宽。

PMOS 在栅极板外侧中点贴一个直径 5 pt 的空心反相泡，栅线接至反相泡外缘。NMOS 与 IGZO 的栅线直接垂直接至栅极板中点。用标签或功能配色标识 IGZO。横放、竖放和镜像共用同一套比例。可用 `mirror=True` 在旋转前沿源漏主轴反射，并用 `Circuit.mos()` 返回的 `d`、`s`、`g` 坐标接线。[图 5 CMOS 符号对照](../examples/fig5_cmos_mos_showcase.svg)

## 纯数字时序图

采用白底独立通道，顶部用窄色带标明阶段和突发区。沿左侧对齐信号名，时钟和单 bit 控制信号的上升沿与下降沿接近垂直，保留轻微斜度。用 `edge` 设置以事件时刻为中点的完整过渡宽度。以周期为时间单位时，默认宽度为一个周期的 2.4%。将 `T0`、`T1` 等周期编号和细浅虚线对齐至时钟上升沿中点。当控制、命令、地址或数据以同一个时钟沿为基准时，各通道直接使用同一时间坐标。必要时单独标出采样沿。使用较粗的数字轨迹、较淡的导线和通道分隔线建立层次。

| 总线语义 | 浅色填充 | 表达方式 |
| --- | --- | --- |
| `command` 命令 | 石板蓝 `#EAF0F6` | 每条命令单元居中写 `ACT`、`WR`、`RD` 或 `NOP` |
| `address` 地址 | 青绿 `#E9F4F1` | 用 `Row 0x1A`、`Col 0x04` 等直接标识地址 |
| `write` 写数据 | 暖沙 `#F8EFE4` | 每个有效节拍标 `D0`、`D1` 等 |
| `read` 读数据 | 浅紫 `#F1EEF7` | 读出节拍与 `RD_VALID` 的有效电平对齐 |
| `X` 不确定 | 浅灰底和淡斜线 | 总线轮廓内保留 `X` 标签 |
| `Z` 高阻 | 无底色 | 用细灰中线表示，在线中央留出 `Z` 标签的空间 |

有效和不确定位段使用六边形包络，边界处采用紧凑的对称交叉。贴画框的端点切平，形成梯形。总线描边为 0.72 pt，交叉点每侧的水平斜边宽由 `bevel` 控制，默认为 1.6 个设计点，窄位段会进一步缩短相邻斜边。事务字居中，留出字宽和两侧空隙。单 bit 控制用高、低平台表达，浅色高电平衬底可强调握手有效区。保留符号、包络和线型，使黑白图也能分辨有效数据、X 与 Z。

双向箭头的端点落在对应事件周期，标签使用斜体 `t` 及正体描述性下标。共用端点的相邻区间可错开高度，让箭头尖端各自可见。仅在需要明确因果关系并且箭头有空白通道时，用细虚线箭头将起点连到命令或数据事件。

示例 4 的 `t_RCD` 从 T0 的 ACT 到 T2 的 WR。`t_WR` 是示例接口在写突发结束 T6 与发出 RD 命令 T9 之间安排的恢复间隔。`t_RL` 从 T9 的 RD 到 T11 首个有效读节拍。读数据在 T11–T15 与 `RD_VALID` 对齐。示例采用定性周期坐标，实际器件的命令约束和延迟取自目标接口规范或测量记录。

### API 与绘制顺序

1. 建立 `DigitalTiming(figure, left, right, top, bottom, start, stop)`，指定窗口坐标与时间范围。在首个上升沿前和末个下降沿后预留边沿过渡所需空间。
2. 调用 `band(start, end, label, fill, color=..., height=14)` 放置阶段色带，再用 `clock(first, cycles, low_y, high_y, period=1, duty=0.5, edge=0.024, label="CLK", numbers_y=..., rising_arrows=False, color=...)` 生成编号、周期虚线与时钟轨迹。`edge` 用时间单位，`numbers_y` 用设计点。
3. 调用 `digital(label, low_y, high_y, initial, changes, edge=0.024, color=..., high_fill=...)` 绘制控制或握手。`changes` 是按时间递增的 `(time, new_level)` 二元组，电平为 `0` 或 `1`。
4. 调用 `bus(label, low_y, high_y, segments, role="command", bevel=1.6, text_size=6.2)` 绘制总线。每个 `BusSegment(end, label=None, state="valid")` 从上一段终点开始，最后一段覆盖至 `stop`。`state` 可取 `valid`、`X`、`Z`。后两种默认显示其状态符号，传入空字符串可省略窄位段的文字。超出有效宽度的文本会提示布局错误。
5. 用 `interval(start, end, y, quantity("t", "RL"), color=...)` 标记延迟，用 `dependency(start, start_y, end, end_y, color=...)` 绘制可选因果箭头。导出后检查虚线是否穿过时钟上升沿中点、总线相交处与相应控制信号的边沿。

