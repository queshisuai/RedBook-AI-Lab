# RedBook-AI-Lab 项目文档

## 项目概述

基于 Ollama 本地大模型的小红书（Xiaohongshu / RedNote）内容智能生成与风格仿写平台。完全合规——不使用爬虫，所有数据用户自行输入，推理本地完成。

## 快速启动

```bash
ollama pull deepseek-r1:7b      # 拉取模型
pip install -r requirements.txt # 安装依赖
streamlit run main.py           # 启动（默认 http://localhost:8501）
```

## 技术栈

- **Python 3.9+** / **Streamlit 1.28+** — Web UI 框架
- **Ollama** — 本地大模型调用（`ollama` Python SDK）
- **PostgreSQL + SQLAlchemy ORM** — 持久化
- **PyYAML / python-dotenv / Streamlit secrets** — 配置管理
- **passlib[bcrypt]** — 密码加密
- **zhipuai** — 陪聊AI 可选联网搜索

## 目录结构

```
RedBook-AI-Lab/
├── main.py                    # Streamlit 入口（页面配置、认证拦截、主页 UI）
├── auth.py                    # 注册/登录/登出（bcrypt）
├── config.yaml                # 默认模型、温度、路径等配置
├── requirements.txt
├── prompts/                   # 外部提示词模板（可热编辑）
│   ├── system.txt, generate_note.txt, style_extract.txt
│   ├── style_mimic.txt, score_10d.txt
├── core/                      # 核心基础设施
│   ├── llm.py                 # Ollama 统一调用（chat/stream_chat + 向后兼容类）
│   ├── prompts.py             # 提示词管理器
│   ├── i18n.py                # 中英双语国际化
│   ├── sidebar.py             # 共享侧边栏组件
│   └── search_tool.py         # 智谱联网搜索
├── pages/                     # Streamlit 多页面
│   ├── 0_Login.py             # 登录/注册
│   ├── 1_Chat.py              # 智能对话（双模式：通用/小红书顾问）
│   ├── 2_Generate.py          # 内容生成（50+ 爆文模板）
│   ├── 3_Style_Mimic.py       # 风格仿写
│   ├── 4_Evaluator.py         # 智能评分（10 维度 + A/B 测试）
│   └── 7_Lover.py             # 专属陪聊AI（8 大数值系统）
├── db/
│   ├── models.py              # 数据库模型定义（User, ChatMessage, Note, StyleMimic, Evaluation）
│   ├── lover_models.py        # Lover 陪聊AI 模型
│   ├── style_mimic_utils.py   # 风格仿写 CRUD
│   └── evaluation_utils.py    # 评分 CRUD
├── generator/
│   ├── templates.py           # 50+ 爆文模板（8 大类）
│   └── note_generator.py      # 笔记生成主逻辑
├── style/
│   ├── extractor.py           # 风格特征提取
│   └── mimic.py               # 风格迁移生成
├── evaluator/
│   └── scorer.py              # 10 维度 LLM 自动评分
├── assets/                    # 图标、示例笔记
│   └── examples/
├── data/
│   ├── public_dataset/
│   └── user_upload/
└── .streamlit/secrets.toml    # 数据库密钥配置
```

## 数据库表

| 表 | 用途 | 关键字段 |
|----|------|----------|
| `users` | 用户账号 | id, username, password_hash |
| `chat_messages` | 聊天记录 | user_id, mode, role, content, model |
| `notes` | 生成笔记 | user_id, title, content, product |
| `style_mimics` | 仿写记录 | user_id, reference_note, style_features, generated_content |
| `evaluations` | 评分记录 | user_id, note_a, note_b, score_a/score_b (JSON) |
| `lovers` | 陪聊AI | user_id, name, stats (JSON), chat_history (JSON) |

所有数据通过 `user_id` 外键隔离。

## 开发约定

### 函数式优先 + 向后兼容
新功能优先写纯函数（如 `generate_full_note()`），旧类接口（如 `NoteGenerator`）保留但不建议新增。参见 `core/llm.py` 和 `generator/note_generator.py` 中的双接口模式。

### 配置优先
- `config.yaml` 管理模型名、温度、路径等
- 数据库配置：优先 `secrets.toml`，回退 `.env` → 默认值
- 见 `db/models.py:9-27` 的配置读取模式

### 国际化
`core/i18n.py` 管理 `TEXTS` 字典，支持 `zh`/`en`。新加文本时同时在两种语言中添加 key。

### 提示词管理
- `prompts/` 目录下是外部 .txt 文件，可热编辑无需重启
- `core/prompts.py` 读取这些文件并提供给各模块
- 见 `generator/note_generator.py` 中引用 `SYSTEM_PROMPT` 和 `GENERATE_NOTE_PROMPT` 的模式

### 模型调用
始终通过 `core.llm.chat(messages, model=model)` 调用。`model=None` 时使用 `config.yaml` 默认模型。各页面模块自主传入 `model` 参数，不在核心层硬编码。

### 流式输出
使用 `core.llm.stream_chat()` 获取生成器，用于实现打字机效果。见 `pages/1_Chat.py` 和 `pages/2_Generate.py`。

### 代码风格
- 中文字段用中文，枚举值/接口字段保持英文
- 函数和变量使用 snake_case
- 类名使用 PascalCase
- docstring 用中文（模块头部）或英文（按上下文一致）
- 保持流式输出代码中使用 `st.write_stream()`

## 注意事项

- 不要修改 `data/user_upload/` 下的用户文件
- 数据库迁移：直接修改 `db/models.py`，首次运行自动 `create_all`
- 新增页面需在 `pages/` 下创建，并在 `core/sidebar.py` 注册
- 所有配置更改优先修改 `config.yaml`，避免硬编码
