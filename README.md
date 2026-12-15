# 文案生成智能体 · RAG × 多平台分支 × 合规检测（脱敏复刻版）

[![tests](https://github.com/hdjd1/coze-copywriting-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/hdjd1/coze-copywriting-agent/actions/workflows/tests.yml)
[![license](https://img.shields.io/badge/license-MIT-16A34A?style=flat-square)](LICENSE)

> 输入一条产品需求，自动产出**小红书 / 公众号**两个平台的口播/图文文案。
>
> 原始智能体基于 **Coze 工作流**（低代码平台）搭建，工作量在于流程编排与 Prompt 迭代，而非手写代码。
> 本仓库是其**设计与提示词的脱敏复刻**：保留工作流结构、RAG 知识库策略、两套平台模板与合规检测环节，
> 并附一个可本地运行的敏感词检查脚本作为最小实现。**所有样本均为虚构产品，不含任何真实品牌、客户或业务数据。**

## 要解决的问题

运营侧写商品文案时，重复劳动集中在三件事上：

1. **查资料**：卖点、成分、适用人群散落在历史稿件和文档里，每次都要翻；
2. **换平台**：同一款产品，小红书要短、口语、有 emoji；公众号要完整、有结构、有承接；
3. **踩红线**：美妆/食品/母婴等类目对功效宣称、极限词、敏感词有合规要求，人工逐句核对费时且易漏。

大模型可以把这三件事压缩进一条流程，但直接接入有两个风险：**一是会编（幻觉），二是会踩线（合规）**。
所以这条链路的设计重点不是"生成"，而是**让生成结果有据可查、有闸门可拦**。

## 链路总览

```mermaid
flowchart LR
    A[输入：产品需求 Brief] --> B{需求完整性检查}
    B -- 缺关键信息 --> B1[回问：补充卖点 / 人群 / 价格]
    B -- 通过 --> C[知识库检索 RAG]
    C --> D[组装上下文：Brief + 召回片段]
    D --> E{平台分支}
    E -- 小红书 --> F1[小红书模板生成]
    E -- 公众号 --> F2[公众号模板生成]
    F1 --> G[敏感词 / 违禁词检测]
    F2 --> G
    G -- 命中 --> H[返回命中词 + 改写建议<br/>重新生成或人工修改]
    G -- 通过 --> I[输出成稿]
```

## 四个关键设计

| 设计 | 说明 |
| :-- | :-- |
| **RAG 知识库** | 将行业资料、历史稿件清洗后分块入库，生成前按需求召回相关片段拼进上下文；让卖点、参数"从资料里来"，降低模型自由发挥的空间。规模与调参口径见 [`docs/knowledge-base.md`](docs/knowledge-base.md) |
| **多平台分支** | 同一份 Brief 分流到小红书 / 公众号两套模板：平台语气、篇幅、结构、emoji 使用规则分别约束，避免"一篇稿改改就发两个平台" |
| **合规校验** | 生成结果先过敏感词 / 极限词词表检测，命中则返回命中词与修改建议，**不直接输出成稿**；校验在生成之后独立执行，不依赖模型自我检查 |
| **需求回问** | Brief 缺少人群、卖点等关键要素时不硬写，直接生成回问话术向用户补料 |

## 仓库结构

```
coze-copywriting-agent/
├─ workflow/design.md          # 工作流节点、变量、分支与异常处理设计
├─ prompts/
│   ├─ system.md               # 角色设定与通用约束
│   ├─ xiaohongshu.md          # 小红书平台模板
│   └─ wechat.md               # 公众号平台模板
├─ docs/
│   ├─ knowledge-base.md       # RAG 知识库：清洗、分块、召回与局限
│   └─ prompt-iteration.md     # Prompt 迭代记录：4 轮 badcase → 改动 → 验证
├─ scripts/sensitive_check.py  # 敏感词 / 极限词检测脚本（可本地运行）
├─ data/
│   ├─ wordlist.example.txt    # 示例词表（通用极限词，非完整合规词库）
│   └─ samples/
│       ├─ briefs.json         # 虚构产品需求样例
│       └─ expected_outputs.md # 对应产出示例（示意结构与语气）
├─ tests/test_sensitive_check.py
└─ .github/workflows/tests.yml # CI：自动跑合规检测脚本与单元测试
```

## 本地运行

```bash
# 敏感词检查：对成稿做合规检测，命中即返回非零退出码
python scripts/sensitive_check.py --text "这是全网最好的保温杯，100% 治愈你的疲惫"
# 或用文件
python scripts/sensitive_check.py --file data/samples/expected_outputs.md

# 单元测试（标准库 unittest）
python -m unittest discover -s tests -t . -v
```

## 自测效果（个人使用口径）

| 指标 | 改造前（人工） | 改造后（智能体初稿 + 人工润色） |
| :-- | :-- | :-- |
| 单篇文案耗时 | 约 30 分钟 | 约 3 分钟 |
| 人工修改工作量 | — | 减少约 50% |

> 说明：以上为个人在真实使用场景中的粗略自测，**不是受控基准测试**；两平台模板可复用于同类内容需求。

## 边界声明

- 本仓库为**基于经验重建的脱敏公开最小版**：Coze 工作流的配置无法直接导出，仓库内以设计文档 + Prompt 模板 + 最小脚本呈现；
- 不包含任何公司的知识库文档、客户数据、品牌名或业务截图；
- Prompt 与样例均为通用示例，直接用于生产前需按所在平台的合规要求替换词表与模板。
