# 04 · 附录（11 个：A–D 在部一，E–K 在部二）

> 输入：01 大纲选题 + 02/03 正文。产出 `part1/appendix.tex`（A–D）与
> `part2/appendix.tex`（E–K）。附录引用正文节号必须是真实存在的节号。

## 一、附录清单与硬性计数

| 附录 | 内容 | 硬性计数 / 格式 |
| --- | --- | --- |
| A | 术语表 | 80–120 条；三列 longtable：中文 / 英文 / 一句话定义 |
| B | 公式与记法速查 | 18–22 行；两列：对象 / 写法 |
| C | 人物与事件年表 | 20–30 行；三列：年 / 事件 / 意义；年份可核 |
| D | 二十条常见误解 | **恰 20 条**；enumerate，每条靶句 + 为何不成立 |
| E | 方法与估算 | 按主题列估算/判别口径：适用条件、输入、边界 |
| F | 参数与对照表 | longtable：对象 / 参数或级别 / 口径与出处 |
| G | 进程与谱系对照 | longtable：时段 / 名称版本 / 关键变化与动因；带年份 |
| H | 练习答案选 | **恰 21 条**；21 章各选一题，给答案要点 |
| I | 参考文献与延伸阅读 | 三层：一手文献 / 综述 / 教材，分组列 |
| J | 缩写与符号索引 | longtable：缩写符号 / 全称与说明（标首现章节） |
| K | 案例复盘 | 三例；每例：时间线 / 根因 / 可迁移教训 |

## 二、格式骨架

### A 术语表（part1/appendix.tex）

```latex
\begin{longtable}{@{}p{3.2cm}p{4.1cm}p{8.0cm}@{}}
\caption{术语中英对照}\label{tab:termA}\\
\toprule\theadrow
\textbf{中文} & \textbf{英文} & \textbf{一句话}\\
\midrule
\endfirsthead
\toprule\theadrow
\textbf{中文} & \textbf{英文} & \textbf{一句话}\\
\midrule
\endhead
\bottomrule
\endlastfoot
<中文> & <english> & <一句话定义> \\
\end{longtable}
```

### D 二十条常见误解（恰 20 条）

```latex
\begin{enumerate}[itemsep=2pt,topsep=4pt,parsep=0pt]
  \item <误解 1：靶句 + 为什么不成立。>
  % … 共 20 条，不多不少
\end{enumerate}
```

### H 练习答案选（恰 21 条）

```latex
\begin{enumerate}[itemsep=2pt,topsep=4pt,parsep=0pt]
  \item 第 1 章选题：<答案要点。>
  % … 第 2 至 21 章各一条，共 21 条
\end{enumerate}
```

### K 案例复盘（三例）

```latex
\noindent\textbf{案例一：<案例名>}
\begin{itemize}
  \item 时间线：<经过与节点。>
  \item 根因：<直接原因与结构性原因。>
  \item 可迁移教训：<对其他主题同样成立的一条。>
\end{itemize}
```

## 三、字数与粒度

- A 每条一句话，不超过 40 字；B/F/G/J 每行只给一条对照，不展开论证。
- I 每层 3–6 条；文献给作者、标题、年份/出处；不列未读过的凑数文献。
- K 三例合计 1200–1800 字；教训必须可迁移，不写成事故八卦。

## 四、禁止事项

1. D 不得 19 或 21 条；H 不得少于或多于 21 条（脚本按 enumerate 条目数核验）。
2. 附录引用正文节号（如"见 3.2"）必须真实存在；查不到就改成不指节号的表述。
3. 年份、标准号、参数值带出处；无出处的数字不进附录表。
4. 不在附录里新造正文未定义的术语；A 表术语须与正文首现定义对应。
5. 不改 longtable 列宽口径之外的版式；不留 `\TODO`。

## 五、自检项

- [ ] 11 个附录齐全；A–D 在 part1，E–K 在 part2。
- [ ] D = 20 条、H = 21 条，逐条数过。
- [ ] C/G 年份可核；I 分三层；J 标首现章节；K 三例各有可迁移教训。
- [ ] 表内无空壳条目（占位除外——交付时占位必须清零）。
- [ ] 引用节号全部有效；无残留 `\TODO`。
