# 本科毕业设计开题报告

**题目：基于RAG的个性化招聘岗位智能推荐系统**

---

## 1. 文献综述

### 1.1 RAG 技术发展脉络

检索增强生成（Retrieval-Augmented Generation, RAG）由 Lewis 等人于 2020 年首次系统提出，其将预训练语言模型的参数化记忆与外部非参数化知识库（如维基百科的稠密向量索引）相结合，通过神经检索器在生成前动态获取相关文档，有效缓解了大模型在知识密集型任务上的幻觉、知识滞后与领域专业性不足等问题[1]。该工作提出了 RAG-Sequence 与 RAG-Token 两种范式，在开放域问答等任务上取得了当时的最优性能，奠定了 RAG 的基础框架。

近年来，RAG 技术快速发展。Gao 等人从 Naive RAG、Advanced RAG 到 Modular RAG 三种范式系统梳理了面向大语言模型的检索增强生成技术，为 RAG 的工程化应用提供了清晰的技术路线图[2]。Hu 与 Lu 对检索增强语言模型（含 RAG 与 RAU）进行了全面综述，系统梳理了检索器、语言模型与增强策略等核心组件，以及其在翻译、对话、知识密集型任务中的应用与评估方法[3]。Wu 等人进一步从检索器设计、检索融合、训练策略及工业应用等维度对 RAG 进行了技术综述，并指出检索质量与计算效率仍是当前的主要挑战[4]。

### 1.2 语义检索与向量表示

语义检索是 RAG 的核心环节，其效果依赖于高质量的文本向量表示。Reimers 与 Gurevych 提出的 Sentence-BERT（SBERT）通过孪生网络结构对 BERT 进行改造，使句子可独立编码为固定维度的向量并通过余弦相似度直接比较，将 10,000 句的相似度搜索时间从约 65 小时缩短至约 5 秒，为大规模语义检索提供了可行方案[5]。Karpukhin 等人提出的密集段落检索（DPR）采用双编码器框架，用稠密向量替代传统 TF-IDF、BM25 等稀疏表示，在开放域问答的段落检索准确率上较 BM25 提升 9%–19%[6]。

针对中文场景，智源研究院发布的 C-Pack 资源包（含 BGE 系列嵌入模型）在 C-MTEB 基准上较此前中文嵌入模型提升约 10%，其 BGE 模型在 MTEB 上达到当时最优水平，为中文岗位描述与简历的语义匹配提供了可靠的基础模型[7]。在向量索引方面，Malkov 与 Yashunin 提出的 HNSW（层次化可导航小世界图）算法已成为近似最近邻搜索的主流方案，被 pgvector 等向量数据库广泛采用，可高效支持高维向量的相似度检索[8]。李莹等人对语义文本相似度计算方法进行了系统综述，将基于字符串、统计、知识库与深度学习的方法进行分类梳理，为文本向量化与相似度度量的技术选型提供了参考[9]。此外，RAG 检索效果还依赖于文档分片策略：固定长度分块简单但易割裂语义，递归字符分割可优先按段落、句号等边界切分以保持语义完整性，语义分块则基于嵌入模型检测主题变化，在检索精度与效率之间需权衡选择；本课题采用中文智能分片策略，与上述研究思路相符。

### 1.3 个性化推荐算法研究现状

推荐系统旨在缓解信息过载，为用户提供个性化内容。赵俊逸等人对协同过滤推荐系统进行了综述，系统介绍了基于内容的推荐、协同过滤与混合推荐等传统方法，以及冷启动、数据稀疏性等关键问题与深度学习在推荐中的应用[10]。Zhang 等人对基于深度学习的推荐系统进行了系统综述，归纳了 MLP、自编码器、CNN、RNN 等架构在评分预测、Top-N 推荐、序列推荐等任务中的应用，并指出深度学习能够从数据中自动学习特征表示，显著提升了推荐效果[11]。推荐系统从协同过滤、内容过滤发展到混合方法，再延伸至图神经网络、强化学习与大语言模型等方向。其中，基于内容的推荐通过分析用户历史偏好与物品特征进行匹配，与简历—岗位的语义匹配具有内在一致性；本课题将简历视为用户画像、岗位视为待推荐物品，通过向量相似度实现个性化 Top-N 推荐，上述研究为本课题提供了理论支撑。

### 1.4 招聘领域智能匹配相关研究

招聘场景下的简历与岗位匹配是典型的语义匹配问题。传统方法依赖关键词匹配与规则筛选，难以捕捉"Python 开发经验"与"熟悉 Python 编程"等表述的语义等价性。徐菲菲等人提出基于 Arc-LSTM 与 Word2Vec 的人职匹配方法，通过 CBOW 模型提取中文简历特征，利用 ArcReLU 优化的 LSTM 实现简历与职位的精准匹配，为中文招聘场景的深度学习匹配提供了可行方案[12]。高子轩等人设计并实现了基于大语言模型的人岗匹配系统，采用语义搜索技术将人工筛选工作从数天缩短至数分钟，验证了 LLM 在招聘匹配场景中的实用价值[13]。Alderham 与 Jaha 采用机器学习与自然语言处理技术对简历进行语义分析，利用 RankSVM 等算法对候选人进行排序，在区分与排序候选人方面取得了较高准确率[14]。Rupeshkumar 等人提出的 Resume2Vec 框架将简历转化为智能嵌入向量，用于求职者跟踪系统（ATS）中的精确候选人匹配，展示了语义嵌入在招聘场景中的有效性[15]。上述研究表明，基于语义相似度的匹配方法能够超越传统关键词匹配，更好地捕捉简历与岗位描述之间的概念关联，减少漏筛与误筛，为构建以简历为输入的岗位推荐系统提供了依据。

综合上述文献，本课题拟将 RAG 的检索增强思想与语义检索、个性化推荐及招聘匹配的研究成果相结合，设计面向个人岗位知识库的文档过滤与语义检索机制，实现基于简历的个性化岗位智能推荐。

---

### 参考文献

[1] Lewis P, Perez E, Piktus A, et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks[C]. NeurIPS, 2020. arXiv:2005.11401.

[2] Gao Y, Xiong Y, Gao Y, et al. Retrieval-Augmented Generation for Large Language Models: A Survey[J]. arXiv:2312.10997, 2023.

[3] Hu Y, Lu Y. RAG and RAU: A Survey on Retrieval-Augmented Language Model in Natural Language Processing[J]. arXiv:2404.19543, 2024.

[4] Wu S, Xiong Y, Cui Y, et al. Retrieval-Augmented Generation for Natural Language Processing: A Survey[J]. CoRR, 2024. OpenReview: bjrU9fIhD3.

[5] Reimers N, Gurevych I. Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks[C]. EMNLP, 2019. arXiv:1908.10084.

[6] Karpukhin V, Oğuz B, Min S, et al. Dense Passage Retrieval for Open-Domain Question Answering[C]. EMNLP, 2020. arXiv:2004.04906.

[7] Xiao S, Liu Z, Zhang P, et al. C-Pack: Packed Resources For General Chinese Embeddings[J]. arXiv:2309.07597, 2023.

[8] Malkov Y A, Yashunin D A. Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs[J]. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2018.

[9] 李莹, 伍胜, 徐聪, 等. 语义文本相似度计算方法研究综述[J]. 软件导刊, 2024, 23(11): 1-11.

[10] 赵俊逸, 庄福振, 敖翔, 等. 协同过滤推荐系统综述[J]. 信息安全学报, 2021, 6(5): 17-34.

[11] Zhang S, Yao L, Sun A, et al. Deep Learning Based Recommender System: A Survey and New Perspectives[J]. ACM Computing Surveys, 2019, 52(1): 1-35.

[12] 徐菲菲, 许赟杰. 基于Arc-LSTM的人职匹配研究[J]. 山东大学学报(理学版), 2021, 56(1): 83-90.

[13] 高子轩, 王敏. 基于大语言模型的人岗匹配系统设计与实现[J]. 电脑知识与技术, 2025.

[14] Alderham A H, Jaha E S. Comparative Semantic Resume Analysis for Improving Candidate-Career Matching[C]. IEEE, 2023.

[15] Rupeshkumar S, Dronavalli S C, Pasem H, et al. Resume2Vec: Transforming Applicant Tracking Systems with Intelligent Resume Embeddings for Precise Candidate Matching[J]. Electronics, 2025, 14(4): 794.

---

## 2. 选题依据、主要研究内容、研究思路及方案

### 2.1 选题依据

随着在线招聘平台的普及，求职者面对海量岗位信息时往往难以高效筛选，而企业同样面临简历与岗位匹配效率低下的问题。传统的基于关键词的检索方式难以捕捉岗位描述与求职者能力之间的语义关联，容易造成"能匹配的没推荐、推荐的又不合适"的困境。检索增强生成（RAG）技术通过将外部知识库与生成模型相结合，能够在对齐语义理解的基础上完成检索与推荐，为构建更智能的招聘匹配系统提供了新的技术路径。本课题拟将RAG技术应用于招聘场景，围绕文档过滤与语义检索两大核心能力，设计并实现一个面向个性化需求的招聘岗位智能推荐系统。

### 2.2 主要研究内容

本课题的研究内容围绕"个性化"与"智能推荐"两个关键词展开。在技术路线上，系统以爬取的BOSS直聘岗位JD或开源岗位数据集构建单一岗位知识库，采用中文智能分片策略对岗位文档进行切分与向量化存储；在检索环节，用户上传TXT或PDF格式的简历作为输入，系统具备文档过滤与语义检索两种能力，在文档级过滤后基于简历内容与岗位描述的向量相似度完成岗位召回。研究将涵盖岗位知识库的构建与数据获取方式、文档过滤机制的实现、语义检索的向量化与相似度计算，以及以简历为输入的岗位推荐流程设计。

### 2.3 研究思路及技术方案

#### 2.3.1 总体思路

系统采用"知识库构建—检索增强—岗位召回"的三阶段架构。系统内置单一岗位JD知识库，数据来源于BOSS直聘等招聘平台的岗位JD爬取，或开源岗位数据集下载，将岗位描述、任职要求等文本导入后经过分片与向量化存入支持向量检索的数据库；当用户上传个人简历（TXT或PDF格式）并发起推荐请求时，系统对简历进行解析与向量化，在岗位知识库中执行文档过滤与语义检索，最终将高相似度的岗位片段作为推荐依据完成召回，整个流程的RAG技术以文档过滤和语义检索为核心。

#### 2.3.2 系统架构设计

系统在逻辑上分为数据层、检索层和应用层。数据层负责岗位文档的存储与向量化表示；检索层实现文档过滤与语义检索；应用层面向用户提供推荐接口与交互界面。各层之间通过明确的接口进行数据传递，便于后续功能扩展与性能优化。

```mermaid
flowchart TB
    subgraph 应用层
        A1[简历上传与推荐请求]
        A2[岗位召回结果展示]
    end

    subgraph 检索层
        B1[文档过滤]
        B2[语义检索]
    end

    subgraph 数据层
        C1[(PostgreSQL + pgvector)]
        C2[嵌入模型]
    end

    A1 --> B1
    B1 --> B2
    B2 --> C1
    B2 --> C2
    C1 --> B2
    B2 --> A2
```

#### 2.3.3 文档过滤机制设计

本系统面向个人岗位知识库，文档过滤采用**两阶段检索**策略，在保证召回率的前提下提升检索性能。

**第一阶段：文档摘要预过滤**。将简历向量与文档表的摘要向量（`summary_embedding`）进行相似度检索，召回 Top-K 个最相关的文档。若召回数大于零，则仅在这些文档对应的分段中进行后续向量检索，从而缩小候选集规模、减少分段表扫描量。

**第二阶段：零召回降级**。若文档摘要检索结果为零（如简历与现有岗位库语义差异较大），则降级为直接在整个分段表上执行向量检索，不再限定文档范围，确保总能召回结果。

数据库层面采用 PostgreSQL 配合 pgvector 扩展，文档表与分段表均为标准关系型设计。文档表需存储摘要及其向量，分段表通过 `document_id` 关联文档；检索时先查文档表（摘要向量），再根据结果决定是限定 `document_id IN (...)` 查分段，还是全表查分段。

```mermaid
flowchart TB
    subgraph 输入
        Q[简历向量]
    end

    subgraph 第一阶段_文档摘要检索
        D1[(Document 表<br/>summary_embedding)]
        R1[摘要向量相似度检索<br/>Top-K 文档]
    end

    subgraph 第二阶段_分段召回
        D2[(Segment 表)]
        R2A["document_id IN (召回文档ID)<br/>限定范围检索"]
        R2B[全表向量检索<br/>零召回降级]
    end

    Q --> D1 --> R1
    R1 -->|召回数 > 0| R2A
    R1 -->|召回数 = 0| R2B
    R2A --> D2
    R2B --> D2
```

#### 2.3.4 语义检索流程设计

语义检索是本系统的核心能力。用户上传的简历经解析提取文本后，作为查询输入通过嵌入模型转化为高维向量，随后在向量数据库中与已存储的岗位文档片段向量进行相似度计算。本系统采用余弦相似度作为度量方式，利用PostgreSQL的pgvector扩展实现向量存储与检索，并借助HNSW索引加速近似最近邻搜索。检索结果按相似度降序排列，并可根据设定的分数阈值进行二次过滤，最终返回Top-K个最相关的岗位片段，作为推荐召回的依据。

```mermaid
sequenceDiagram
    participant U as 用户
    participant S as 检索服务
    participant E as 嵌入模型
    participant DB as 向量数据库

    U->>S: 上传简历（TXT/PDF）
    S->>E: 简历文本向量化
    E-->>S: 查询向量
    S->>DB: 文档摘要预过滤 → 分段向量检索（零召回则全表检索）
    Note over DB: 余弦相似度 + HNSW索引
    DB-->>S: 相似度排序的文档片段
    S->>S: 分数阈值过滤、Top-K截断
    S-->>U: 返回召回的岗位片段
```

#### 2.3.5 文档处理与向量化流程

在知识库构建阶段，系统需要对岗位文档进行预处理、分片与向量化。岗位数据来源于BOSS直聘等平台的爬取或开源数据集的下载，以TXT或PDF格式导入后，经文件类型识别、文本提取与清洗、中文智能分片、向量生成与存储完成入库。其中，中文智能分片采用递归分割策略，优先按段落、换行、句号等语义边界进行切分，在保证单块长度可控的前提下尽量保持语义完整性；分片之间可设置重叠区域，以减少边界截断带来的信息损失。向量化采用轻量级开源嵌入模型：文档入库时需生成摘要（如岗位名称与核心要求拼接）并向量化写入 `document.summary_embedding`，供两阶段检索中的文档预过滤使用；每个分片映射为固定维度的向量写入 `segment.embedding`，为分段级语义检索提供基础。

```mermaid
flowchart LR
    subgraph 文档输入
        D1[岗位JD TXT/PDF]
    end

    subgraph 预处理
        P1[文本提取]
        P2[文本清洗]
    end

    subgraph 分片
        P3[中文智能分片]
    end

    subgraph 向量化
        P4[嵌入模型]
        P5[向量存储]
    end

    D1 --> P1 --> P2 --> P3 --> P4 --> P5
```

#### 2.3.6 数据模型设计

系统采用单一岗位JD知识库设计，不涉及多知识库的添加与管理。数据库选型为 PostgreSQL + pgvector，即关系型数据库与向量扩展的组合，不引入 MongoDB 等文档型或 NoSQL 技术。核心实体包括文档与文档分段，表结构采用纯关系型设计，字段类型均为标准 SQL 类型（uuid、varchar、text、timestamp、vector 等），查询均使用标准 SQL 关系运算。

**文档表（document）**：存储岗位JD文件。`summary` 存储文档摘要（如岗位名称、核心要求等概要文本），`summary_embedding` 为摘要的向量表示，用于两阶段检索中的第一阶段——简历向量与摘要向量的相似度检索，以预筛选候选文档。`name`、`file_type` 用于标识与分类。`created_at` 记录上传时间。删除采用**物理删除**，删除岗位JD时直接删除文档记录及其关联分段，无需软删除字段。

**分段表（segment）**：存储分片后的文本及向量。通过 `document_id` 关联文档；`embedding` 存储分段向量，配合 pgvector 的 HNSW 索引进行相似度检索；`chunk_position` 记录分片顺序。两阶段检索中，第二阶段根据文档摘要召回结果，在 `document_id IN (召回文档ID)` 限定的分段子集内检索，或零召回时全表检索。

```mermaid
erDiagram
    DOCUMENT ||--o{ SEGMENT : "splits_into"

    DOCUMENT {
        uuid id PK
        string name
        text summary
        vector summary_embedding
        string file_type
        timestamp created_at
    }

    SEGMENT {
        uuid id PK
        uuid document_id FK
        text content
        vector embedding
        integer chunk_position
        integer chunk_size
        timestamp created_at
    }
```

检索逻辑与 2.3.3 一致：先对 `Document.summary_embedding` 做向量检索得到文档ID列表；若列表非空，则在 `Segment` 上执行 `document_id IN (列表)` 的向量检索；若列表为空，则直接在 `Segment` 全表做向量检索。

#### 2.3.7 岗位推荐流程

岗位推荐以用户简历为输入、岗位知识库为检索对象。系统内置单一岗位JD知识库，数据来源于BOSS直聘等招聘平台的岗位JD爬取，或从开源渠道下载的岗位数据集，经分片与向量化后存入向量数据库。用户上传TXT或PDF格式的简历后，系统对简历进行文本解析与提取，将简历内容作为查询输入，在岗位知识库中执行文档过滤与语义检索，根据简历与岗位描述的向量相似度召回最匹配的岗位片段。整个流程为"简历上传—解析向量化—文档过滤—语义检索—岗位召回"，无需用户额外填写偏好或画像，个性化程度完全由简历内容与岗位库的语义匹配决定。

```mermaid
flowchart TB
    subgraph 数据来源
        D1[BOSS直聘爬取]
        D2[开源岗位数据集]
    end

    subgraph 岗位JD知识库
        K1[岗位JD导入]
        K2[分片与向量化]
        K3[(岗位向量库)]
    end

    subgraph 用户输入
        U1[简历上传TXT/PDF]
    end

    subgraph 检索召回
        R1[简历解析与文本提取]
        R2[文档过滤]
        R3[语义检索]
        R4[岗位召回结果]
    end

    D1 --> K1
    D2 --> K1
    K1 --> K2 --> K3
    U1 --> R1
    R1 --> R2 --> R3
    R3 --> K3
    R3 --> R4
```

#### 2.3.8 技术选型说明

后端采用 FastAPI 构建异步 API 服务，数据库选用 PostgreSQL 并配合 pgvector 扩展，同时承担关系型存储与向量检索两种能力。文档列表、分段管理等查询均使用标准关系型 SQL 实现，便于开发与维护。嵌入模型采用轻量级开源方案以在效果与资源消耗之间取得平衡。前端可采用 Vue 等主流框架实现简单的 Web 界面，便于用户上传简历与查看岗位召回结果。

---

## 3. 工作进度及具体安排

| 阶段 | 时间安排 | 主要工作内容 |
|------|----------|--------------|
| 文献调研与需求分析 | 第1–2周 | 完成文献综述，明确系统功能需求与性能指标 |
| 系统设计与环境搭建 | 第3–4周 | 完成详细设计文档，搭建开发环境与数据库 |
| 岗位数据获取与知识库构建 | 第5–6周 | 爬取或下载岗位JD，实现分片、向量化与存储流程 |
| 检索模块开发 | 第7–8周 | 实现文档过滤与语义检索核心逻辑 |
| 简历解析与推荐流程集成 | 第9–10周 | 完成简历上传解析、检索召回与基础交互界面 |
| 测试与优化 | 第11–12周 | 功能测试、性能调优与问题修复 |
| 论文撰写与答辩准备 | 第13–14周 | 撰写毕业论文，准备答辩材料 |

---

## 4. 指导教师意见

（对课题方案的可行性、深度、广度及工作量的意见）

校内指导教师：_____________  
校外指导教师：_____________  
年    月    日

---

## 5. 教研室意见

教研室主任：_____________  
年    月    日

---

*说明：开题报告作为毕业设计答辩委员会对学生答辩资格审查的依据材料之一，此报告应在指导教师指导下，由学生填写，将作为毕业设计成绩考查的重要依据，经指导教师和教研室审查后签署意见生效。*
