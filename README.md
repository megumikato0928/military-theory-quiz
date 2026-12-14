# 军事理论刷题

依据《复习资料（已加页码）.pdf》制作的学生复习刷题网站，模板来自 [LX-sta/freshman-handbook-quiz](https://github.com/LX-sta/freshman-handbook-quiz)。纯前端静态页面，无需安装、无需联网，可离线使用，也可直接部署到 GitHub Pages。

- 在线访问：https://megumikato0928.github.io/military-theory-quiz/
- 仓库地址：https://github.com/megumikato0928/military-theory-quiz

## 题库

共 **685 题**，全部来自《复习资料（已加页码）.pdf》（共 100 页），每道题均标注了原资料页码：

| 题型 | 数量 |
|---|---|
| 单选题 | 213 |
| 多选题 | 241 |
| 判断题 | 231 |
| **合计** | **685** |

## 功能

- **随机练习（优先覆盖新题）**：每次题数可选 20 / 50 / 100 道，从筛选后的题库中抽取；出题优先级为“没做过的优先 → 做得少的优先 → 最久没做的优先”，同等条件随机，逐套覆盖完整题库，大幅减少重复刷题
- **题型筛选**：可按单选题 / 多选题 / 判断题自由组合
- **逐题即时批改**：每答一题立即判对错，显示正确答案和来源页码
- **判断题订正**：答案为“错”的判断题，作答后在解析中显示正确说法（答题前不显示）
- **错题集**：错题自动收录，支持逐题展开查看；**连对 3 次自动移出**（普通练习和错题重练中答对都计入连对，答错一次连对清零重新累计）
- **错题背诵**：纯复习模式，先回想再显示答案，不影响连对进度
- **错题重练**：逐题即时批改并显示连对进度
- **进度保存**：答题中途刷新/关闭浏览器不丢进度（含批改状态）；练习统计、错题集保存在浏览器本地（localStorage）
- **进度同步**：首页“导出进度”生成压缩后的短进度码（约 1～3 千字符，可直接发微信），“导入进度”粘贴后即可把错题、连对、统计、抽题记录迁移到另一台设备（导入会覆盖本设备当前进度；旧版 `JSL1` 进度码仍可导入）
- **累计做题去重**：累计做题按做过的不同题目数统计，同一题在普通练习、错题重练中重复作答都不重复计数；完成练习和总正确率仍按练习/作答次数统计
- **选项乱序**：单选 / 多选选项每次会话随机打乱，避免死记选项位置

## 文件结构

```
military-theory-quiz/
├── index.html                    # 入口页面
├── 军事理论刷题-单文件版.html      # 全部资源内联的单文件版（用于分发）
├── .nojekyll                     # 让 GitHub Pages 不做 Jekyll 处理
├── css/style.css                 # 样式
├── js/app.js                     # 应用逻辑
├── js/data.js                    # 题库数据（由脚本生成）
├── tools/
│   ├── parse_pdf.py              # 从 PDF 解析生成 data.js
│   └── build_single.py           # 生成单文件版
├── 复习资料（已加页码）.pdf        # 题库源文件
└── README.md
```

## 本地使用

- **方式一（推荐分发）**：直接把 `军事理论刷题-单文件版.html` 发给同学（微信/QQ 均可），对方双击打开即可刷题，一个文件就是整个网站。
- **方式二**：保留整个文件夹，双击 `index.html` 打开。
- **方式三**：在文件夹里运行 `python -m http.server 8765`，浏览器访问 `http://localhost:8765` 即可。

## 部署到 GitHub Pages

1. 在 GitHub 新建一个公开仓库（例如 `military-theory-quiz`）。
2. 把本文件夹里的所有文件上传到仓库 **main 分支的根目录**（保证 `index.html` 在根目录）。也可以在本地用命令行推送：

   ```bash
   cd military-theory-quiz
   git init -b main
   git add .
   git commit -m "初始提交：军事理论刷题网站"
   git remote add origin https://github.com/<你的用户名>/<仓库名>.git
   git push -u origin main
   ```

3. 打开仓库页面 → **Settings** → **Pages** → **Build and deployment**：
   - Source 选择 **Deploy from a branch**
   - Branch 选择 **main**，目录选择 **/(root)**
   - 点击 **Save**
4. 等待 1～2 分钟，页面顶部会出现访问地址：`https://<你的用户名>.github.io/<仓库名>/`。

> 之后每次修改题库并推送后，GitHub Pages 会自动重新发布。

## 重新生成题库

题库源头是 PDF 文件：

1. 安装依赖：`pip install pypdf`
2. 把 `复习资料（已加页码）.pdf` 放在项目根目录，或把路径作为参数：
   ```bash
   python tools/parse_pdf.py "复习资料（已加页码）.pdf"
   ```
   脚本会自动解析题目、选项和答案，重新生成 `js/data.js`。
3. 运行 `python tools/build_single.py` 重新生成单文件版。

## 说明

- 数据仅存在当前浏览器中：换浏览器、换设备或清除浏览记录会清空错题集与统计。
- 题干与答案均按 PDF 原样整理；若原资料有多处表述重复的题目，已全部保留，以便与原文页码一一对应。
