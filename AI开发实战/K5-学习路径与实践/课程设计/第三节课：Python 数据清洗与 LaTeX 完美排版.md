## **一、 课程定位与目标**

**1. 本节核心逻辑**

- **告别手工劳动**：不用 Excel 手动拉公式，用 Python 脚本处理数模/论文数据。
    
- **告别格式崩溃**：不用 Word 调行间距，用 LaTeX 生成顶刊级别的 PDF。
    
- **AI 作为桥梁**：AI 负责写 Python 代码处理数据，AI 负责写 LaTeX 代码排版文档，你负责**决策和逻辑**。
    

**2. 课前环境验收（快速过）**

- [ ] 终端输入 `python --version` 能看到版本号。
    
- [ ] 终端输入 `pip list` 能看到 `pandas` 等包。
    
- [ ] VS Code 已安装 `LaTeX Workshop` 插件。
    
- [ ] 终端能调用 Gemini CLI 或 Claude。
    

---

## **二、 Python 数据分析：商科生的核武器（30分钟）**

> _讲师旁白：“Excel 处理 5 万行数据就会卡死，而 Python 处理 500 万行只要几秒。今天我们不背语法，我们教你如何用自然语言指挥 Python 干活。”_

**1. 常用数据分析包安装（终端实操）**

- 在 VS Code 终端中执行：
    
    Bash
    
    ```
    pip install pandas numpy matplotlib seaborn openpyxl
    pip3 install numpy pandas matplotlib scipy scikit-learn openpyxl
    pip3 install scikit-learn -i https://pypi.tuna.tsinghua.edu.cn/simple
    pip3 install scipy -i https://pypi.tuna.tsinghua.edu.cn/simple
    ```
    
- **一句话解释核心包**：
    
    - **Pandas**：超级加强版 Excel，处理表格数据。
        
    - **Matplotlib/Seaborn**：超级画图工具，生成学术级图表。
        
    - **NumPy**：数学计算基础（做数模必备）。
        

**2. 实战：数模竞赛数据清洗（AI 驱动）**

- **素材分发**：一道经典美赛/国赛题目及其 CSV/Excel 数据集。
    
- **工作流演示**：
    
    1. **新建脚本**：在 VS Code 新建 `analysis.py`。
        
    2. **AI 生成代码**：
        
        - 在终端/侧边栏问 AI：“请帮我写一段 Python 代码，读取 `data.csv`，查看前 5 行，并检查是否有缺失值。”
            
        - _（Copy 代码 -> 粘贴 -> 运行）_
            
    3. **数据处理**：
        
        - 任务：计算某列的增长率，并剔除 3 倍标准差以外的异常值。
            
        - Prompt：“请用 Pandas 计算 'Sales' 列的同比增长率，并过滤掉 Z-score 大于 3 的异常行。”
            
    4. **可视化输出**：
        
        - 任务：画一张高大上的折线图/热力图。
            
        - Prompt：“请用 Seaborn 画一张时间序列折线图，设置学术风格（whitegrid），保存为 `result_chart.png`，分辨率设为 300dpi。”
            

**3. 关键技巧：Pandas 直接转 LaTeX**

- **必杀技**：演示 `df.to_latex()`。
    
- 让 Python 直接把分析好的表格变成 LaTeX 代码，**完全跳过 Excel 复制粘贴**的步骤。
    

---

## **三、 LaTeX 入门与 VS Code 编译（20分钟）**

**1. 为什么商科生要用 LaTeX？**

- **信号理论（Signaling）**：一份 LaTeX 排版的简历/论文，在教授和面试官眼中自带“硬核”、“严谨”的信号。
    
- **公式自由**：输入 `E = mc^2` 比在 Word 里找符号快一万倍。
    

**2. VS Code 编译 LaTeX 实操**

- **Hello World**：
    
    - 新建 `main.tex`。
        
    - 输入最简代码框架。
        
    - **编译方式**：点击 VS Code 右上角的“Play”按钮（或 Ctrl+Alt+B），展示右侧即时生成的 PDF。
        
- **解决报错**：
    
    - _预警_：LaTeX 报错通常很难看懂。
        
    - _解法_：直接把报错信息扔给 CLI —— “Explain this LaTeX error and fix it”。
        

---

## **四、 简历重构：打造你的第一份“代码简历”（15分钟）**

**1. 模板解析**

- **分发素材**：`resume_template.tex`（精选的简洁风模板，支持中文）。
    
- **结构讲解**：
    
    - `\name{你的名字}`
        
    - `\section{教育背景}`
        
    - `\cventry{时间}{学校}{专业}{}{}{}`
        

**2. 现场改写**

- 任务：把一段实习经历填进去。
    
- **AI 辅助**：
    
    - Prompt：“请把这段运营实习经历改写成 STAR 原则的 Bullet points，强调数据分析能力（Python/Excel），并格式化为 LaTeX 的 itemize 列表代码。”
        
- **编译预览**：看着自己的简历瞬间变成专业排版。
    

---

## **五、 论文实战：从数据到 PDF 的完整闭环（15分钟）**

**1. 论文模板解析**

- **分发素材**：`paper_template.tex`（美赛/国赛标准模板）。
    
- 讲解如何引用参考文献（BibTeX）——这是 Word 最痛苦的地方，却是 LaTeX 最轻松的地方。
    

**2. “流水线”作业演示**

- **场景**：我们要把刚才 Python 跑出来的结果填进论文里。
    
- **步骤**：
    
    1. **插图**：在 `.tex` 文件里插入刚才 Python 生成的 `result_chart.png`。
        
        - CLI 提问：“写一段 LaTeX 代码，插入一张图片，宽度 0.8 倍页宽，居中，标题为‘2024年销售趋势预测’。”
            
    2. **插表**：把 Python `df.to_latex()` 输出的代码粘贴进去。
        
    3. **写公式**：
        
        - CLI 提问：“把这个公式转成 LaTeX：收益等于价格乘以数量减去成本。” -> `R = P \times Q - C`。
            

---

## **六、 课后作业与总结**

**1. 总结**

- 你今天不仅学会了 Python 数据分析，还学会了 LaTeX 排版。
    
- 你掌握了一套“可复现的学术工作流”：数据变了，脚本重跑一遍，PDF 自动更新。这在 Word 里是不可能的。
    

**2. 作业（GitHub 提交）**

- **必做**：提交一份用 LaTeX 排版的个人简历 PDF。
    
- **选做（硬核）**：
    
    - 用 Python 分析提供的数模数据集。
        
    - 生成一张图表。
        
    - 将图表插入 LaTeX 论文模板，生成一份 2 页的简短分析报告。
        
    - 将 `.py` 代码和 `.tex` 文件推送到 GitHub。
        

---

## **给讲师的备课 Tips（Python 版）**

1. **Python 环境是最大变数**：
    
    - 大家的电脑里可能有 Anaconda，可能有原生 Python，可能有 Python 3.8 也有 3.12。
        
    - **建议**：课前强调使用 **VS Code 的虚拟环境 (venv)** 或者直接用 Conda 环境，确保 `pip install` 的包能被 VS Code 识别到。
        
2. **Matplotlib 中文乱码问题**：
    
    - 这是 Python 画图的经典大坑。
        
    - **准备**：提前准备好一段解决中文乱码的代码片段（设置字体为 SimHei 或 Arial Unicode MS），让学生直接复制粘贴，不要现场调试字体路径，会死人的。
        
3. **LaTeX 编译器选择**：
    
    - 既然是中文简历/论文，务必让学生在 LaTeX Workshop 设置里把编译链（Recipe）设为 **xelatex**，否则中文会不显示或乱码。
        
4. **素材包准备清单**：
    
    - `analysis_demo.py` (你的演示代码备份)
        
    - `data.csv` (清洗前的数据)
        
    - `resume_template.tex` (简历模板)
        
    - `paper_template.tex` (论文模板)
        
    - `clean_data_snippet.txt` (解决中文乱码和常用 Pandas 操作的 Cheat Sheet)