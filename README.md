# OrangeBook · 橙皮书

**快速安装**

```bash
npx skills add https://github.com/scf-stem/orangebook
```

OrangeBook 将每节课的逐字稿、课堂纪要、PPT 和实物图整理成学生可以独立复习的中文图解教材。默认一课一册。

## 使用场景

- 新课教材制作、课程续写和讲解补全
- 图解知识点、重点标记、教师手写批注与手绘提示
- 中文教材审稿、分层复习路线与自主评价
- PDF 排版、逐页审校与交付

## 使用方法

安装后，在支持 Agent Skills 的工具（如 Codex 或 Claude Code）中提供本课材料，例如：

> 使用 OrangeBook，将这节课的逐字稿、课件和实物图整理成学生可独立复习的中文图解教材，并附上自测、答案与首日复习路线。

完整工作流程和 PDF 辅助工具的使用方式见 [SKILL.md](SKILL.md)。

## 参考资料与工具

- [学习任务与负担控制](references/learning-design.md)
- [教材编辑与验收](references/teaching.md)
- [中文教材审稿](references/chinese-editing.md)
- [教师批注与手绘标记](references/annotations.md)
- [五页教学样例（PDF）](references/teaching-samples.pdf)
- [PDF 辅助脚本](scripts/)（需要 Python 3 和 PyMuPDF，可通过 `python3 -m pip install pymupdf` 安装依赖）

中文审稿规则借鉴了 [stop-slop](https://github.com/hardikpandya/stop-slop)，相关许可见 [stop-slop-LICENSE.txt](references/stop-slop-LICENSE.txt)。
