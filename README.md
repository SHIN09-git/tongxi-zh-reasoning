# 同席 · 中文推理评测集

**钟房的钟快七分钟。有人听到它敲了八下才出门。按标准时间，出门时最早是几点？**

这是第一案中的两条线索。六个虚构案件共 60 道四选一题，考查时间推算、证词冲突、信息不足、否定和更正。每案混入 24 条旁支记录。可以只测选项，也可以同时看回答者找到了哪些证据。

**Tongxi** is a Chinese reasoning development set with six fictional cases, 264 records and 60 multiple-choice questions. Each public question has a reference answer and case-local evidence IDs. The scorer runs offline with the Python standard library.

[案例](data/cases.json) · [题本](data/questions.jsonl) · [答卷模板](examples/blank.json) · [答案与证据](reference/key.json) · [数据说明](DATA.md)

## 用第一题试跑

在仓库根目录用 Python 3.10 或更高版本执行。无需安装第三方库、模型或游戏。

```sh
python score.py examples/one.json
python -m unittest -v
```

样例只作答一题。输出中的 `total` 为 60，`submitted`、`correct`、`exact_evidence` 和 `joint` 均为 1。所有比率都以整套 60 道题为分母，漏答不会抬高成绩。

| 案件 | 需要分辨的线索 |
| --- | --- |
| TX01 熄灯前的钟房 | 准钟、快钟和门禁记录 |
| TX02 退潮的码头 | 渡船靠岸、步行时间和汽笛 |
| TX03 散场后的剧院 | 排练记录、正式演出和临时变更 |
| TX04 天文台的黑伞 | 同款雨伞、设备日志和纸条校对 |
| TX05 旧报馆的底片 | 工卡转借、镜像和广播延迟 |
| TX06 温室夜雨 | 进出路线、水表、降雨和目击证词 |

## 评自己的答案

1. 给作答者提供 `data/` 下的两个文件，按 `case_id` 匹配题目和案件。不同案件的记录编号独立。
2. 复制 [空白答卷](examples/blank.json) 为 `submission.json`，把 `answer` 填成 A、B、C 或 D。选填 `evidence`，使用该案的整数记录编号。
3. 运行 `python score.py submission.json --details`，查看分案结果和逐题诊断。若需避免泄题，请让评分者单独保管 `reference/`、`examples/`、文档和测试。

```json
{"TX01-01": {"answer": "D", "evidence": [3, 9]}}
```

第一题中，第 3 条说钟房的钟快七分钟，第 9 条提到敲八下。按晚八点推回七分钟，标准时间为 19:53。选项 D 与标注的两条证据都匹配。

公开的是开发集。题目和答案均可见，适合调试、比较信息取舍和复核错误。请勿据此宣称盲测成绩或对其他任务的普遍提升。

## 使用许可 / License

本版采用 [SHIN09 Research License 1.0](LICENSE)。符合条件的独立用户可以借助 Claude 开展研究，也可以自行评测 Claude 并发表结果。Anthropic 及代其行事者不得使用许可覆盖的材料训练或评测 AI 模型或系统。[基础条款](MITNC-1.1.txt)和[适用范围](LICENSING.md)列出具体条件和例外。

This release uses the [SHIN09 Research License 1.0](LICENSE). Eligible independent users can use Claude for research and publish their own evaluations of Claude. Anthropic and those acting for it may not use covered material to train or evaluate AI models or systems. See the [Base Terms](MITNC-1.1.txt) and [scope and exceptions](LICENSING.md).

v2.0.0 更新了许可，题目、答案及评分规则保持不变。[v1.0.0 的原授权](https://github.com/SHIN09-git/tongxi-zh-reasoning/blob/4ebff898c7936db51f3fd562c37ec308400ca104/LICENSING.md)继续有效。
