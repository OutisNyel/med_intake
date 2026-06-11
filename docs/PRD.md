# 智能结构化病历智能体 PRD

> 项目定位：一个面向实习简历展示的、从 0 到 1 构建的大语言模型智能结构化病历智能体。  
> V1.0 验收目标：产品主 pipeline 跑通。  
> V1.1 / V1-Eval：补完整评估模块，作为简历展示的核心加分项。

---

## 1. 背景与定位

本项目旨在构建一个基于大语言模型的智能结构化病历采集系统。系统输入端面向患者，输出端面向执业医师，覆盖患者诊前到医生正式接诊前的前半段流程。

该系统不是“AI 医生”，也不是诊断或治疗建议系统，而是一个：

**患者病史采集 + 智能追问 + 结构化病历整理 + 医生接诊前只读摘要面板。**

长期来看，该结构化病历模块将作为未来完整问诊智能体系统的前置部分，为后续问诊、随访、质控、评估和多模态材料处理提供结构化基础。

---

## 2. 核心目标

### 2.1 V1.0 产品目标

V1.0 的核心目标是跑通产品主 pipeline：

患者登录  
→ 选择科室或指定医生  
→ 输入主诉  
→ 智能体进行多轮病史采集  
→ 系统持续维护 `medical_record_json`  
→ 患者确认提交  
→ 提交后生成症状 summary 与 `patient_summary`  
→ 进入医生队列  
→ 医生打开只读病历页面  
→ PostgreSQL 保存 session、snapshot、agent log、medical record

### 2.2 V1.1 / V1-Eval 目标

V1.1 / V1-Eval 的目标是构建完整评估模块，证明结构化病历采集系统对下游诊断标签命中任务有增益。

核心评估方式：

raw text baseline  
vs  
structured `medical_record_json`

二者分别输入同一组 eval 模型，输出 3 个诊断候选，再与公开数据集诊断标签做严格字符串匹配，计算 Top-1 / Top-3 Accuracy。

---

## 3. 非目标

V1.0 明确不做以下内容：

1. 不提供诊断、疑似疾病、初步印象、鉴别诊断。
2. 不提供治疗建议、用药建议、检查建议。
3. 不生成体格检查结论。
4. 不做急诊分诊或危险信号优先中断流程。
5. 不做真实医院 HIS/EMR 对接。
6. 不做文件/图片上传、OCR、多模态材料识别。
7. 不做医生编辑回写。
8. 不做患者提交后的追加或修改。
9. 不做历史摘要自动复用，V1.0 仅预留接口。
10. 不做 SSE/WebSocket 流式交互，V1.0 REST 优先。
11. 不做字段级权限控制。
12. 不做复杂医院组织架构、排班、会诊、医助角色。

---

## 4. 用户与角色

V1.0 包含三类角色：

### 4.1 患者

患者负责：

- 手机号 + 密码登录。
- 选择目标科室或指定医生。
- 通过聊天窗口输入主诉。
- 回答智能体生成的问题和结构化控件。
- 在采集过程中更正历史回答。
- 在确认页查看基于 JSON 渲染的只读表单。
- 确认提交或返回继续补充。
- 提交后查看自己的只读表单。

患者提交后不可修改、不可追加。后续版本可增加提交后补充/更正功能。

### 4.2 医生

医生负责：

- 登录医生端。
- 查看个人指定队列。
- 查看所属科室队列。
- 打开患者提交的结构化病历结果。
- 打开记录后自动标记为已查看。
- 手动将已查看记录标记为未读。

医生端 V1.0 只读，不支持编辑或回写。

### 4.3 管理员 / 开发者

管理员 / 开发者负责：

- 管理 mock 科室、mock 医生、mock 用户。
- 查看采集 session。
- 查看每轮 JSON snapshot。
- 查看 agent log。
- 查看完整 rendered prompt、model raw output、parsed output、schema 校验结果。
- 排查模型输出异常、schema 异常、状态异常。
- 管理症状 RAG 初始知识库与 pgvector 索引，具体管理能力可逐步补充。

---

## 5. 版本边界

### 5.1 V1.0

V1.0 必须完成：

- 患者端登录。
- 医生端登录。
- 管理员/开发者后台基础入口。
- RBAC 权限控制。
- 患者选择 mock 科室或 mock 医生。
- 聊天式病史采集页。
- 结构化 UI schema 渲染。
- 多轮智能体采集。
- `medical_record_json` 状态维护。
- 每轮 snapshot 保存。
- 完整 agent logs 保存。
- 确认页。
- 患者提交。
- 提交后症状 summary 与 `patient_summary` 生成。
- 医生队列。
- 医生只读详情页。
- PostgreSQL 持久化。
- SQLAlchemy 2.x ORM。
- Alembic schema migration。
- OpenRouter API 接入。
- Prompt 模板 Git 管理。
- 症状标准化 RAG：PostgreSQL + pgvector + 抽象接口。

### 5.2 V1.1 / V1-Eval

V1.1 / V1-Eval 实现：

- 公开数据集随机抽样 50 条。
- 诊断字段剥离。
- 模型辅助诊断泄漏检查。
- 患者自然语言改写。
- structured route 与 raw route 对照。
- 3 个 eval 模型。
- 每个模型输出 3 个诊断候选。
- 严格字符串匹配。
- Top-1 / Top-3 Accuracy。
- 多模型平均值。
- structured 胜出模型数量。
- Eval 结果存 PostgreSQL。
- Eval 报告页面或导出报告。

---

## 6. 产品主流程

### 6.1 患者主流程

```mermaid
flowchart TD
    A[患者登录] --> B[选择科室或指定医生]
    B --> C[进入采集页]
    C --> D[自然语言输入主诉]
    D --> E[智能体更新 medical_record_json]
    E --> F{信息是否收集完成}
    F -- 否 --> G[返回下一轮 UI schema]
    G --> H[患者回答控件或自由文本]
    H --> E
    F -- 是 --> I[进入患者确认页]
    I --> J{患者确认提交?}
    J -- 返回补充 --> K[自由文本补充]
    K --> E
    J -- 确认提交 --> L[冻结记录并提交]
    L --> M[生成症状 summary 和 patient_summary]
    M --> N[进入医生队列]
```

### 6.2 医生主流程

```mermaid
flowchart TD
    A[医生登录] --> B[查看个人队列和科室队列]
    B --> C[未查看 / 已查看分页]
    C --> D[打开患者记录]
    D --> E[自动标记为已查看]
    E --> F[查看只读病历页面]
    F --> G[可手动标记未读]
```

### 6.3 管理员 / 开发者主流程

```mermaid
flowchart TD
    A[管理员登录] --> B[管理 mock 用户/医生/科室]
    A --> C[查看 sessions]
    C --> D[查看 session_snapshots]
    C --> E[查看 agent_logs]
    E --> F[查看 rendered_prompt / raw_output / 校验结果]
    A --> G[查看异常 session]
```

---

## 7. 患者端交互设计

### 7.1 页面形态

患者采集页采用聊天窗口为主的布局，类似 ChatGPT：

- 完整保留历史聊天。
- 用户可向上滚动查看历史。
- 智能体消息中嵌入结构化控件。
- 已提交控件保留在聊天历史中，但变成只读状态。

### 7.2 输入方式

V1.0 支持：

- 自然语言输入。
- 单选。
- 多选。
- 文本输入。
- 精确数字输入，例如时间、体温、持续天数。
- 滑动栏，例如疼痛评分 0-10。

V1.0 不支持：

- 文件上传。
- 图片上传。
- 身体部位图。
- OCR。
- 多模态抽取。

### 7.3 一轮最多问题数量

智能体根据上下文动态决定每轮问题数量，但一次最多不超过 3 个问题。

主诉相关、需要认真回忆的问题应少问。  
背景兜底问题可适度合并。

### 7.4 是否解释为什么问

V1.0 患者侧不默认展示“为什么问这个”，减少阅读负担。

### 7.5 更正机制

采集过程中允许患者更正历史回答。

规则：

- 结构化控件回答：点击“更正”后重新打开原控件，并带入原答案。
- 自由文本回答：点击“更正”后展示文本框，让患者重新描述。
- 更正不直接改旧 JSON。
- 更正作为新一轮输入进入智能体循环。
- 旧回答在页面历史中可标记为已更正。
- 医生端不展示更正历史，只展示最终结果。
- 后台 snapshot / agent log 保留过程信息。

### 7.6 确认页

当智能体判断采集完成后，患者进入确认页。

确认页展示：

- 基于当前 `medical_record_json` 渲染的只读表单。
- 患者可以确认提交。
- 患者可以点击“我想补充”。

点击“我想补充”后：

- 系统展示自由文本输入框。
- 患者输入补充内容。
- 当前已收集 JSON 与补充内容一起送回智能体循环。
- 智能体重新更新状态。

确认页不允许直接编辑 JSON 或表单字段。

### 7.7 提交后

患者提交后：

- 本次记录冻结。
- 患者不可修改。
- 患者不可追加。
- 患者可查看基于最终 JSON 渲染的只读表单。
- 患者可看到提交目标和提交状态。

---

## 8. 医生端设计

### 8.1 医生队列

医生端队列展示：

- 患者 ID。
- 提交时间。
- 主诉。
- 年龄 / 性别，如已采集。

队列支持：

- 未查看。
- 已查看。
- 打开记录后自动标记已查看。
- 医生可手动标记未读。

### 8.2 可见性规则

患者采集前必须选择：

- 科室；或
- 指定医生。

如果选择科室：

- 记录进入科室医生队列。
- 该科室医生可见。

如果选择指定医生：

- 记录只进入该医生个人队列。
- 不进入科室公共队列。

V1.0 中一个医生只属于一个科室。

### 8.3 医生详情页

医生打开患者记录后，看到只读页面，布局顺序为：

1. 传统门诊病历风格结构化预览。
2. 患者自述风格摘要 `patient_summary`。
3. 详细结构化字段。
4. `unknown` 字段直接显示“未知”。

医生端不显示：

- 诊断。
- 初步印象。
- 治疗建议。
- 用药建议。
- 检查建议。
- 患者更正历史。
- 模型调试日志。
- ReAct 调试轨迹。

### 8.4 顶部门诊病历风格预览

顶部预览不由模型单独生成，而是由后端模板从以下数据渲染：

- `medical_record_json`
- 症状 `summary`
- `patient_summary`

模板展示：

- 主诉。
- 现病史。
- 既往史。
- 过敏史。
- 用药史。
- 个人史。
- 家族史。
- 辅助检查。
- 补充说明。

不包含“初步印象”。

---

## 9. 智能体设计

### 9.1 模型入口

V1.0 使用 OpenRouter API。

后端提供 LLM Adapter 抽象，不把业务逻辑绑定到具体模型或 provider。

`.env` 配置：

```env
OPENROUTER_API_KEY=...
OPENROUTER_BASE_URL=...
OPENROUTER_DEFAULT_MODEL=...
OPENROUTER_TIMEOUT_SECONDS=...
```

后端日志记录实际使用的：

- provider
- model_name
- prompt_template_version
- rendered_prompt
- model_raw_output
- token usage
- latency

### 9.2 Prompt 管理

Prompt 模板使用 Git 跟踪，不放数据库后台随手编辑。

建议目录：

```text
prompts/
  collection_agent/
    v1.0.md
  post_submit_summary/
    v1.0.md
  eval_rewrite/
    v1.0.md
  eval_diagnosis_node/
    v1.0.md
```

每次模型调用保存：

- prompt_template_name
- prompt_template_version
- rendered_prompt
- model_raw_output

### 9.3 采集策略

智能体采用混合追问策略：

第一优先级：主诉驱动。  
第二优先级：粗粒度字段兜底。

完成标准：

- 当前主诉相关的重点细粒度信息已经收集完成。
- 粗粒度基础病史字段已兜底覆盖。

V1.0 不做危险信号专门处理。

### 9.4 单次模型调用职责

每一轮采集模型调用在一次迭代中完成：

1. 理解患者本轮输入。
2. 更新 `medical_record_json`。
3. 更新 `collection_state`。
4. 判断是否完成采集。
5. 如果未完成，生成下一轮 `next_ui_schema`。
6. 如果完成，进入确认页。

模型返回严格 JSON。

### 9.5 输出协议

采集模型返回结构示例：

```json
{
  "updated_state": {
    "medical_record": {},
    "collection_state": {}
  },
  "is_collection_complete": false,
  "next_action": "ask_patient",
  "next_ui_schema": {
    "title": "请补充疼痛情况",
    "components": []
  },
  "doctor_output": null
}
```

采集完成时：

```json
{
  "updated_state": {
    "medical_record": {},
    "collection_state": {}
  },
  "is_collection_complete": true,
  "next_action": "show_confirmation",
  "next_ui_schema": null,
  "doctor_output": null
}
```

### 9.6 Eval 单轮模式

V1.1 / V1-Eval 复用原采集 pipeline，但启用 eval 单轮模式。

模式参数：

```json
{
  "mode": "eval_single_turn",
  "allow_followup": false,
  "force_complete": true
}
```

此时智能体：

- 基于单条患者自然语言输入一次性生成 `medical_record_json`。
- 不继续追问。
- 不生成下一轮 UI schema。
- 未知信息写 `unknown`。
- Eval 只使用 `medical_record_json` 字段。

---

## 10. Medical Record JSON

### 10.1 顶层字段

V1.0 顶层字段固定为：

```text
chief_complaint
history_of_present_illness
past_history
allergy_history
medication_history
personal_history
family_history
auxiliary_examinations
additional_notes
```

### 10.2 字段状态

V1.0 极简处理字段状态：

- 有明确值：写具体值。
- 无明确值：写 `"unknown"`。

原则：

**未知也是结构化结果；字段尽量存在，不因未知而消失。**

医生端直接显示“未知”。

### 10.3 结构风格

采用：

**大字段扁平 + 关键字段嵌套。**

扁平字段：

- chief_complaint
- past_history
- allergy_history
- medication_history
- personal_history
- family_history
- additional_notes

嵌套字段：

- history_of_present_illness
- auxiliary_examinations

### 10.4 现病史结构

`history_of_present_illness` 采用外层固定字段 + 症状动态细节。

外层固定字段建议：

```json
{
  "onset_time": "unknown",
  "main_symptoms": [],
  "associated_symptoms": [],
  "aggravating_factors": "unknown",
  "relieving_factors": "unknown",
  "self_treatment": "unknown",
  "course_change": "unknown",
  "current_status": "unknown",
  "symptom_details": {}
}
```

### 10.5 症状细节

`symptom_details` 的 key：

- 优先使用英文标准 key。
- 找不到标准 key 时允许自由文本 key。
- key 来源由症状 RAG 提供候选 standard_key。
- 症状内部字段完全由模型动态生成。
- 每个症状在提交后生成一个中文自然语言 `summary` 字段。

示例：

```json
{
  "chief_complaint": "腹痛 1 天",
  "history_of_present_illness": {
    "onset_time": "1 天前",
    "main_symptoms": ["腹痛"],
    "associated_symptoms": ["恶心"],
    "aggravating_factors": "unknown",
    "relieving_factors": "unknown",
    "self_treatment": "unknown",
    "course_change": "unknown",
    "current_status": "仍有腹痛",
    "symptom_details": {
      "abdominal_pain": {
        "display_name": "腹痛",
        "location": "上腹部",
        "nature": "阵发性绞痛",
        "severity": "6/10",
        "duration": "1 天",
        "relation_to_meals": "unknown",
        "summary": "患者上腹部阵发性绞痛约 1 天，疼痛评分约 6/10，进食关系未知。"
      },
      "nausea": {
        "display_name": "恶心",
        "duration": "半天",
        "vomiting": "无",
        "summary": "患者伴恶心约半天，未明确呕吐。"
      }
    }
  },
  "past_history": "unknown",
  "allergy_history": "unknown",
  "medication_history": "unknown",
  "personal_history": "unknown",
  "family_history": "unknown",
  "auxiliary_examinations": [],
  "additional_notes": "unknown"
}
```

### 10.6 辅助检查

辅助检查字段保留，但不强制细问。

逻辑：

- 患者未提到检查：不强行追问。
- 粗粒度兜底可问“本次不适是否做过检查或看过医生”。
- 患者提到检查后，再结构化采集。

建议结构：

```json
{
  "auxiliary_examinations": [
    {
      "exam_name": "血常规",
      "exam_time": "昨天",
      "key_results": "白细胞升高",
      "abnormality": "unknown"
    }
  ]
}
```

---

## 11. UI Schema

### 11.1 组件类型

V1.0 支持：

- `text`
- `textarea`
- `single_choice`
- `multiple_choice`
- `number`
- `slider`

其中 `textarea` 可作为文本输入的扩展形式。

V1.0 不支持上传控件。

### 11.2 UI Schema 示例

```json
{
  "title": "请补充疼痛情况",
  "description": "",
  "components": [
    {
      "type": "slider",
      "field": "medical_record.history_of_present_illness.symptom_details.abdominal_pain.severity",
      "label": "疼痛程度",
      "min": 0,
      "max": 10,
      "step": 1,
      "unit": "分",
      "required": false,
      "default_value": 5,
      "error_message": "请选择 0-10 之间的疼痛程度"
    },
    {
      "type": "single_choice",
      "field": "medical_record.history_of_present_illness.symptom_details.abdominal_pain.location",
      "label": "疼痛主要在什么部位？",
      "options": [
        {"label": "上腹部", "value": "上腹部"},
        {"label": "下腹部", "value": "下腹部"},
        {"label": "左侧腹部", "value": "左侧腹部"},
        {"label": "右侧腹部", "value": "右侧腹部"},
        {"label": "不清楚", "value": "unknown"}
      ],
      "required": false
    }
  ]
}
```

### 11.3 交互规则

- 每轮最多 3 个问题。
- 提交后的控件变为只读。
- 更正时重新打开原控件或文本框。
- 患者提交前的确认页是只读表单。
- 患者如需补充，必须回到智能体循环，不直接改表单字段。

---

## 12. 症状 RAG

### 12.1 定位

症状 RAG 用于：

- 症状表达标准化。
- 召回候选 standard_key。
- 辅助 `symptom_details` key 归一。

症状 RAG 不用于：

- 诊断。
- 治疗建议。
- 急诊分诊。
- 疾病知识推理。

### 12.2 数据来源

V1.0 使用手写小型 symptom mapping，后续扩展公开医学术语资源。

第一版可覆盖 20-50 个常见症状。

### 12.3 存储与检索

V1.0 使用：

**PostgreSQL + pgvector**

但通过抽象接口隔离：

```python
class SymptomRetriever:
    def retrieve(self, query: str, top_k: int = 5) -> list[str]:
        ...
```

第一版实现：

```python
class PgvectorSymptomRetriever(SymptomRetriever):
    ...
```

### 12.4 返回内容

V1.0 症状 RAG 只返回 candidate `standard_key` 列表。

示例：

```json
["abdominal_pain", "nausea", "diarrhea"]
```

不返回 aliases、followup_fields、UI 控件配置或医学解释。

模型根据 prompt 说明决定是否采用候选 key，并动态生成症状内部字段。

### 12.5 Embedding 来源

V1.0 先抽象接口，具体 embedding provider 实现时再选。

---

## 13. 提交后 Summary 生成

### 13.1 生成时机

提交后统一生成，不在每轮交互中生成。

### 13.2 模型调用

患者确认提交后，系统独立调用一次模型。

该调用负责：

1. 为每条症状生成中文自然语言 `summary`。
2. 生成患者自述风格摘要 `patient_summary`。

该调用不负责：

- 继续追问。
- 诊断。
- 治疗建议。
- 生成医生端 HTML。
- 生成门诊病历预览。

### 13.3 保存位置

每条症状的 `summary` 直接写入 `medical_record_json.history_of_present_illness.symptom_details.<symptom_key>.summary`。

`patient_summary` 存入 `medical_records.patient_summary`。

### 13.4 失败处理

如果提交后 summary 模型调用失败：

1. 重试一次。
2. 仍失败则不阻塞提交。
3. 记录仍进入医生队列。
4. 医生端结构化内容正常显示。
5. `patient_summary` 和症状 summary 显示“生成失败”。

所有模型调用均记录进 `agent_logs`。

---

## 14. 安全边界与提示

### 14.1 患者端提示

采集开始前提示：

> 本系统仅用于病史采集和信息整理，不提供诊断、治疗建议或用药建议。

### 14.2 医生端提示

结果页提示：

> 本页面内容由系统根据患者回答自动整理，仅供接诊前参考，最终内容需由执业医师确认。

### 14.3 安全边界

V1.0 不做诊断、不做治疗建议、不做急诊分诊。

如果后续加入危险信号处理，应作为单独版本设计。

---

## 15. 权限与身份

### 15.1 登录方式

V1.0 使用手机号 + 密码登录。

- 手机号必填。
- 登录后系统内部生成匿名 `patient_id`。
- 其他基础信息可后续补充。
- 病历数据通过 `patient_id` 关联，不直接使用手机号作为外键。

后续可升级：

- 手机号 + mock 验证码。
- 手机号 + 真实短信验证码。

### 15.2 RBAC

V1.0 使用较完整 RBAC：

- users
- roles
- permissions
- user_roles
- role_permissions

权限范围：

- 接口级权限。
- 数据范围权限。
- 不做字段级权限。

### 15.3 数据范围

患者：

- 只能查看自己的记录。
- 只能创建自己的采集 session。

医生：

- 可查看指定给自己的记录。
- 可查看所属科室队列记录。
- 不可查看其他科室记录。

管理员 / 开发者：

- 可查看 mock 数据。
- 可查看 session。
- 可查看 snapshots。
- 可查看 agent logs。
- 可查看异常会话。

---

## 16. 后端技术栈

### 16.1 技术选型

- 前端：Vue 3
- 后端：FastAPI
- 数据库：PostgreSQL
- ORM：SQLAlchemy 2.x ORM
- Migration：Alembic
- 向量检索：PostgreSQL + pgvector
- 模型 API：OpenRouter
- Prompt：Git 管理
- 部署：先本地跑通，pipeline 稳定后提供 Docker Compose 脚本

### 16.2 API 风格

V1.0 REST 为主。模型调用期间前端显示 loading。

后续可增加：

- SSE。
- WebSocket。
- 异步任务队列。

---

## 17. API 设计

### 17.1 患者端

```http
POST /auth/register
POST /auth/login
GET  /patients/me
POST /sessions
POST /sessions/{session_id}/turn
GET  /sessions/{session_id}/state
POST /sessions/{session_id}/confirm
POST /sessions/{session_id}/retry
GET  /patients/me/records
GET  /patients/me/records/{record_id}
```

### 17.2 医生端

```http
POST /doctor/login
GET  /doctor/records?view_status=unviewed
GET  /doctor/records?view_status=viewed
GET  /doctor/records/{record_id}
POST /doctor/records/{record_id}/mark-unread
```

### 17.3 管理员 / 开发者端

```http
POST /admin/login
GET  /admin/sessions
GET  /admin/sessions/{session_id}
GET  /admin/sessions/{session_id}/snapshots
GET  /admin/sessions/{session_id}/logs
GET  /admin/records
GET  /admin/departments
POST /admin/departments
GET  /admin/doctors
POST /admin/doctors
GET  /admin/users
```

### 17.4 Eval 预留 / V1.1

```http
POST /eval/datasets/import
POST /eval/runs
GET  /eval/runs/{eval_run_id}
GET  /eval/runs/{eval_run_id}/results
GET  /eval/runs/{eval_run_id}/report
```

---

## 18. 数据库设计

### 18.1 数据库原则

关系明确、需要查询和权限判断的数据使用普通字段和外键。  
变化快、结构复杂的智能体状态使用 JSONB。  
表结构变化使用 Alembic migration 管理。

### 18.2 核心表

#### users

保存登录账户。

字段示例：

- id
- phone
- password_hash
- created_at
- updated_at

#### patients

保存患者身份映射。

字段示例：

- id
- user_id
- patient_id
- age
- sex
- created_at
- updated_at

年龄、性别可选。

#### doctors

保存医生 mock 数据。

字段示例：

- id
- user_id
- doctor_name
- department_id
- created_at
- updated_at

V1.0 一个医生只属于一个科室。

#### departments

保存 mock 科室。

字段示例：

- id
- name
- created_at
- updated_at

#### roles / permissions / user_roles / role_permissions

RBAC 表。

#### sessions

保存一次采集会话的当前状态。

字段示例：

- id
- patient_id
- target_department_id
- target_doctor_id
- session_status
- current_state_json JSONB
- current_round_index
- created_at
- updated_at

`session_status`：

- `in_progress`
- `pending_confirmation`
- `submitted`
- `exception`

#### session_snapshots

保存每轮页面 / 状态回放数据。

字段示例：

- id
- session_id
- round_index
- patient_input JSONB
- ui_schema JSONB
- after_state JSONB
- snapshot_type
- created_at

snapshot 用于记录：

**患者看到了什么、提交了什么、提交后状态变成什么。**

不单独做 `chat_messages` 表，患者端聊天历史从 snapshots 回放。

#### agent_logs

保存所有模型调用日志。

字段示例：

- id
- session_id
- record_id
- round_index
- call_type
- provider
- model_name
- prompt_template_version
- rendered_prompt TEXT
- model_raw_output TEXT
- parsed_output_json JSONB
- validation_result JSONB
- retry_count
- error_type
- latency_ms
- prompt_tokens
- completion_tokens
- total_tokens
- created_at

V1.0 `call_type` 只包含：

- `collection_turn`
- `post_submit_summary`

重试用 `retry_count` 表示。

#### medical_records

保存最终提交后的病历结果。

字段示例：

- id
- session_id
- patient_id
- target_department_id
- target_doctor_id
- medical_record_json JSONB
- patient_summary TEXT
- doctor_view_status
- submitted_at
- viewed_at
- created_at
- updated_at

`doctor_view_status`：

- `unviewed`
- `viewed`

#### symptom_knowledge

症状 RAG 知识库表。

字段示例：

- id
- standard_key
- display_name
- source_payload JSONB
- embedding VECTOR
- created_at
- updated_at

V1.0 RAG 返回只使用 `standard_key`。

### 18.3 Eval 相关表，V1.1

#### eval_datasets

- id
- name
- language
- source
- created_at

#### eval_samples

- id
- dataset_id
- raw_original_text
- diagnosis_label
- deidentified_text
- patient_natural_language
- created_at

#### eval_runs

- id
- name
- sample_count
- eval_models JSONB
- created_at

#### eval_results

- id
- eval_run_id
- sample_id
- route_type
- eval_model
- input_payload JSONB
- result_set JSONB
- label_set JSONB
- top1_hit BOOLEAN
- top3_hit BOOLEAN
- created_at

`route_type`：

- `raw`
- `structured`

---

## 19. Agent 日志与异常处理

### 19.1 保存内容

V1.0 保存：

- 每轮完整 rendered prompt。
- 模型原始输出 model_raw_output。
- parsed output JSON。
- validation result。
- token 用量。
- 模型调用耗时。
- provider / model_name。
- prompt_template_version。
- retry_count。
- error_type。

脱敏后续再做。

V1.0 不设置日志保留周期，长期保存，方便调试。

### 19.2 ReAct-style Debug Log

系统保存结构化调试轨迹，但不展示给患者或医生。

日志记录：

- 本轮输入。
- 当前 state。
- agent action。
- decision_summary。
- after_state。
- next_ui_schema。
- errors。

不依赖模型私有思维链，不向用户展示模型推理过程。

### 19.3 JSON / Schema 校验失败

处理流程：

1. 后端校验模型返回 JSON。
2. 后端校验业务 schema。
3. 失败后重试一次。
4. 重试仍失败，保留上一个合法 JSON state。
5. 渲染上一个有效状态。
6. 告知用户系统异常。
7. 页面提供“重试”和“查看当前已收集内容”两个操作。
8. 不污染正式 `medical_record_json`。

业务状态只显示：

`exception`

详细错误类型进入 `agent_logs.error_type`，例如：

- `json_parse_error`
- `schema_validation_error`
- `model_retry_failed`
- `db_save_error`
- `submit_failed`
- `unknown_error`

---

## 20. V1.1 / V1-Eval 设计

### 20.1 Eval 目标

证明结构化系统对下游诊断标签命中任务有增益。

不是证明系统会诊断。

产品侧仍不展示诊断结果。

### 20.2 数据集策略

语言：

- 中文优先。
- 找不到合适中文数据集再用英文。

数据类型：

- 真实门诊病历 / 临床记录优先。
- 在线问诊数据可用。
- 疾病分类文本数据可用。
- 第一优先级是先跑通 eval pipeline。

首轮样本量：

- 随机抽 50 条公开数据集样本。

### 20.3 数据预处理

流程：

1. 从公开数据集抽取 50 条。
2. 提取诊断 label 作为 `label_set`。
3. 模型辅助剥离诊断字段。
4. 确保诊断 label 不进入输入。
5. 将去诊断后的病历内容改写成患者自然语言。
6. 同一份患者自然语言进入 raw route 与 structured route。

注意：

诊断 label 不能进入改写 prompt、结构化系统或 eval 模型输入。

### 20.4 两条路线

#### Raw Route

患者自然语言输入  
→ eval 模型  
→ 输出 3 个诊断候选  
→ 与 `label_set` 评分

#### Structured Route

患者自然语言输入  
→ 原采集智能体 eval_single_turn 模式  
→ 生成 `medical_record_json`  
→ 直接把 JSON 原样输入 eval 模型  
→ 输出 3 个诊断候选  
→ 与 `label_set` 评分

### 20.5 Eval 模型

使用 3 个 eval 模型，排除单一模型偏差。

每个模型使用：

- 相同 prompt。
- 相同 temperature。
- 相同输出格式。
- 相同诊断候选数量。
- 不接收 label。

每个模型输出：

```json
{
  "diagnoses": [
    "诊断候选1",
    "诊断候选2",
    "诊断候选3"
  ]
}
```

### 20.6 匹配方式

V1.1 采用严格字符串匹配。

命中条件：

- 输出诊断字符串与 label 字符串完全一致。

不做：

- 同义词归一。
- label mapping。
- ICD / SNOMED 标准化。
- 中英文归一。

后续可扩展。

### 20.7 指标

报告：

- 每个模型 raw Top-1。
- 每个模型 structured Top-1。
- 每个模型 raw Top-3。
- 每个模型 structured Top-3。
- 平均 Top-1。
- 平均 Top-3。
- structured 胜出模型数量。

### 20.8 Eval 结果存储

Eval 结果存 PostgreSQL。

报告可以从 PostgreSQL 读取并生成表格。

---

## 21. 开发里程碑

### Milestone 1：基础工程与数据库

- FastAPI 项目结构。
- Vue 3 项目结构。
- PostgreSQL 连接。
- SQLAlchemy 2.x。
- Alembic 初始化。
- 基础表：users、patients、doctors、departments、sessions、medical_records。
- RBAC 基础表。
- OpenRouter adapter。
- Prompt 文件结构。

### Milestone 2：患者主流程

- 手机号 + 密码登录。
- mock 科室/医生选择。
- 创建 session。
- 患者聊天采集页。
- UI schema 渲染。
- `POST /sessions/{id}/turn`。
- `sessions.current_state_json` 更新。
- `session_snapshots` 保存。

### Milestone 3：智能体主循环

- 采集 prompt v1。
- 严格 JSON 输出。
- schema 校验。
- 失败重试。
- 异常回退。
- agent_logs 保存完整 prompt/raw output/token/latency。
- 症状 RAG 接口与 pgvector 初版。

### Milestone 4：确认与提交

- 患者确认页。
- 返回补充。
- 提交冻结。
- 创建 medical_record。
- 提交后 summary 模型调用。
- 症状 summary 写回 JSON。
- patient_summary 保存。
- 失败重试和兜底。

### Milestone 5：医生端

- 医生登录。
- 医生队列。
- 个人队列 / 科室队列可见性。
- 未查看 / 已查看。
- 打开自动标记已查看。
- 手动标记未读。
- 医生只读详情页。

### Milestone 6：管理员 / 开发者后台

- 管理 mock 科室。
- 管理 mock 医生。
- 管理 mock 用户。
- 查看 sessions。
- 查看 snapshots。
- 查看 agent_logs。
- 查看异常 session。

### Milestone 7：V1.0 收尾

- 安全提示。
- 权限检查。
- 异常页。
- 基础样式。
- README。
- 本地启动文档。
- 可选 Docker Compose 脚本预备。

### Milestone 8：V1.1 / V1-Eval

- 数据集导入。
- 随机抽样 50 条。
- 诊断字段剥离。
- 患者自然语言改写。
- raw route。
- structured route。
- 3 模型 eval。
- Top-1 / Top-3。
- PostgreSQL 结果保存。
- 报告生成。

---

## 22. V1.0 验收标准

V1.0 验收定义：

**产品主 pipeline 跑通即视为 V1.0 完成。**

必须满足：

1. 患者可以手机号 + 密码登录。
2. 患者可以选择科室或指定医生。
3. 患者可以输入主诉。
4. 智能体可以进行至少数轮采集。
5. 前端可以根据 UI schema 渲染控件。
6. 患者回答后，系统可以更新 `medical_record_json`。
7. 系统可以保存每轮 snapshot。
8. 系统可以保存完整 agent log。
9. 患者可以进入确认页。
10. 患者可以返回补充。
11. 患者可以确认提交。
12. 提交后生成 medical_record。
13. 提交后独立模型调用生成症状 summary 与 `patient_summary`。
14. 医生可以在队列看到记录。
15. 医生可以打开只读病历页面。
16. 医生打开后自动标记已查看。
17. 医生可以手动标记未读。
18. 管理员可以查看 session、snapshot、agent log。
19. 异常时不丢失上一个合法 state。
20. 全流程数据保存到 PostgreSQL。

---

## 23. V1.1 / V1-Eval 验收标准

V1.1 / V1-Eval 完成标准：

1. 可以导入公开数据集样本。
2. 可以随机抽取 50 条。
3. 可以提取诊断 label。
4. 可以剥离诊断字段。
5. 可以用模型改写患者自然语言。
6. raw route 可以跑通。
7. structured route 可以复用 eval_single_turn 模式跑通。
8. structured route 直接使用 `medical_record_json` 输入 eval 模型。
9. 3 个 eval 模型均输出 3 个诊断候选。
10. 严格字符串匹配可以计算 Top-1 / Top-3。
11. 结果存入 PostgreSQL。
12. 能展示每个模型结果。
13. 能展示平均值。
14. 能展示 structured 胜出模型数量。

---

## 24. 主要风险与约束

### 24.1 医疗边界风险

系统容易被误解为诊断系统。  
解决方式：

- 患者端和医生端明确提示。
- 不生成诊断、治疗、初步印象。
- Eval 诊断节点只用于离线评估，不进入产品功能。

### 24.2 数据隐私风险

V1.0 保存完整 prompt 和 raw output，可能包含敏感信息。  
解决方式：

- 仅管理员/开发者可查看。
- RBAC 限制。
- 后续真实用户试用前增加脱敏、保留周期和导出限制。

### 24.3 模型输出不稳定

系统依赖严格 JSON。  
解决方式：

- JSON 校验。
- schema 校验。
- 失败重试一次。
- 回退上一个合法 state。
- 保存完整日志。

### 24.4 动态字段不稳定

`symptom_details` 内部字段由模型动态生成，可能存在命名不一致。  
解决方式：

- Prompt 约束使用 snake_case 英文字段名。
- 症状外层 key 通过 RAG 标准化。
- 医生端优先展示症状 summary，而不是动态字段列表。

### 24.5 Eval 标签匹配过严

严格字符串匹配会低估实际效果。  
解决方式：

- V1.1 明确这是保守基线。
- 后续增加同义词归一和 label mapping。

### 24.6 Eval 数据泄漏

公开病历可能包含诊断字段。  
解决方式：

- 先提取 label。
- 再剥离诊断字段。
- 模型辅助检查残留 label。
- label 不进入改写、结构化或 eval 输入。

---

## 25. 简历叙事重点

该项目应重点突出：

1. 从 0 到 1 设计并实现医疗场景 LLM 产品。
2. 将高风险“AI 问诊”拆解为低风险前置结构化病历采集模块。
3. 使用严格 JSON 输出协议构建可控智能体。
4. 使用 UI schema 实现聊天与结构化控件智能切换。
5. 通过 PostgreSQL + JSONB 保存结构化状态。
6. 通过 snapshots 实现状态回放。
7. 通过 agent_logs 记录完整模型调用链路。
8. 使用症状 RAG 做 standard_key 标准化，而非诊断 RAG。
9. 通过医生队列和 RBAC 形成完整产品闭环。
10. 通过 V1.1 Eval 对照实验验证结构化输出的下游增益。

---

## 26. 当前最终决策摘要

- 产品定位：结构化病历采集智能体，不是 AI 医生。
- 输入端用户：患者。
- 输出端用户：执业医师。
- V1.0：产品 pipeline 跑通。
- V1.1：Eval 模块。
- 技术栈：Vue 3 + FastAPI + PostgreSQL + SQLAlchemy 2.x + Alembic。
- 模型 API：OpenRouter。
- Prompt：Git 管理。
- 数据库迁移：Alembic。
- 症状 RAG：PostgreSQL + pgvector + 抽象接口。
- 采集页：聊天窗口 + 内嵌控件。
- 控件：单选、多选、文本、数字、滑动栏。
- 每轮问题：最多 3 个。
- 医生端：只读。
- 患者提交后：只读，不可修改。
- `medical_record_json`：大字段扁平 + 关键字段嵌套。
- unknown：合法字段值，医生端直接显示“未知”。
- 症状 summary：提交后独立模型调用生成。
- `patient_summary`：提交后独立模型调用生成。
- 顶部病历预览：后端模板渲染。
- Eval：50 条公开数据集随机样本，3 个模型，3 个诊断候选，严格字符串匹配，Top-1 / Top-3。
