# RedBook-AI-Lab

基于 Ollama 本地大模型的小红书内容智能生成与风格仿写平台

## 项目简介 / Project Introduction

**中文：**

RedBook-AI-Lab 是一个完全合规、不使用任何爬虫技术的毕业设计项目。本项目基于 Ollama 本地大模型，提供以下核心功能：

- 🤖 **智能对话**：与本地大模型进行自然语言交互，支持双模式切换
- ✍️ **内容生成**：基于 50+ 种爆文模板，一键生成小红书风格笔记
- 🎨 **风格仿写**：从现有笔记中提取风格特征，生成相同风格的原创内容
- 📊 **智能评分**：10 维度自动评估生成内容的质量，支持 A/B 测试
- 💕 **专属陪聊AI**：8大数值系统，个性化AI伴侣
- 📜 **历史记录**：所有功能均支持历史记录查看、搜索、删除管理

**English:**

RedBook-AI-Lab is a fully compliant graduation project that does not use any web scraping techniques. Based on Ollama local LLM, this project provides:

- 🤖 **Intelligent Chat**: Natural language interaction with local LLM, dual-mode switching
- ✍️ **Content Generation**: Generate Xiaohongshu-style notes using 50+ viral templates
- 🎨 **Style Mimicry**: Extract style features from existing notes and generate original content with the same style
- 📊 **Smart Scoring**: Automatic 10-dimensional quality assessment of generated content, A/B testing support
- 💕 **Exclusive Companion AI**: 8-value system, personalized AI companion
- 📜 **History Records**: All features support history viewing, searching, and deletion management

## 技术栈 / Tech Stack

- **Python 3.9+**
- **Streamlit** - Web 界面框架
- **Ollama** - 本地大模型运行环境
- **PostgreSQL** - 数据库（用户数据、聊天记录、笔记等）
- **SQLAlchemy** - ORM 框架
- **PyYAML** - 配置文件管理
- **Pandas** - 数据处理

## 安装步骤 / Installation

### 第一步：安装 Ollama

**Windows:**
```bash
# 访问 https://ollama.ai/download 下载安装包
# 或使用 winget
winget install Ollama.Ollama
```

**macOS:**
```bash
# 使用 Homebrew
brew install ollama
```

**Linux:**
```bash
# 使用官方安装脚本
curl -fsSL https://ollama.ai/install.sh | sh
```

### 第二步：拉取模型

启动 Ollama 服务后，在终端执行：

```bash
# 推荐模型
ollama pull deepseek-r1:7b
ollama pull llama3.1:8b

# 如果显存不足，可以使用更小的模型
ollama pull deepseek-r1:1.5b
# 或其他兼容模型
ollama pull qwen2.5:7b
ollama pull llama3.1:3b
```

### 第三步：安装项目依赖

**Windows PowerShell 用户（推荐）：**

```powershell
# 方法1：使用安装脚本（推荐）
.\install_deps.ps1

# 方法2：手动安装
# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt
```

**其他系统：**

```bash
# 安装所有依赖
pip install -r requirements.txt

# 或手动安装
pip install streamlit ollama pyyaml pandas sqlalchemy psycopg2-binary python-dotenv passlib[bcrypt] pydantic
```

**重要提示**：如果遇到 `No module named 'sqlalchemy'` 或 `No module named 'bcrypt'` 错误，请确保：
1. 已激活虚拟环境
2. 已运行 `pip install -r requirements.txt`
3. 如果使用 PowerShell，可能需要先运行：`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### 第四步：配置 PostgreSQL 数据库

1. **安装 PostgreSQL**
   - Windows: 访问 https://www.postgresql.org/download/windows/
   - macOS: `brew install postgresql`
   - Linux: `sudo apt-get install postgresql postgresql-contrib`

2. **创建数据库**
   ```sql
   CREATE DATABASE redbook_ai;
   ```

3. **配置数据库连接（两种方式任选其一）**

   **方式1：使用 secrets.toml（推荐，Streamlit 原生支持）**
   
   已自动创建 `.streamlit/secrets.toml` 文件，默认配置：
   ```toml
   [database]
   host = "localhost"
   port = "5432"
   dbname = "redbook_ai"
   user = "postgres"
   password = "123456"
   ```
   
   如需修改，编辑 `.streamlit/secrets.toml` 文件，改为你的实际配置。
   
   **方式2：使用 .env 文件**
   
   已自动创建 `.env` 文件，默认配置：
   ```env
   DATABASE_URL=postgresql://postgres:123456@localhost:5432/redbook_ai
   ```
   
   如需修改，编辑 `.env` 文件，改为你的实际配置：
   ```env
   DATABASE_URL=postgresql://用户名:密码@主机:端口/数据库名
   ```
   
   **注意**：如果两种方式都配置了，优先使用 `secrets.toml`。

### 第五步：运行项目

**Windows PowerShell 用户：**

```powershell
# 方法1：使用启动脚本（推荐）
.\run.ps1

# 方法2：手动运行
# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 启动应用
streamlit run main.py
# 或
py -m streamlit run main.py
```

**macOS/Linux 用户：**

```bash
# 确保 Ollama 服务正在运行（默认端口 11434）
# 然后启动 Streamlit 应用
streamlit run main.py
```

应用将在浏览器中自动打开，默认地址：`http://localhost:8501`

**注意**：
- 如果遇到 `streamlit` 命令未找到的错误，请使用 `py -m streamlit` 或 `python -m streamlit` 代替
- 首次运行会自动创建数据库表，无需手动创建
- 详细使用说明请参考 [使用文档.md](使用文档.md)

## 项目结构 / Project Structure

```
RedBook-AI-Lab/
├── main.py                      # Streamlit 一键启动入口
├── auth.py                      # 用户认证模块
├── requirements.txt             # 依赖列表
├── config.yaml                  # 配置文件（模型名、温度等）
├── CLAUDE.md                    # AI 助手开发约定文档
├── README.md                    # 项目说明
├── 使用文档.md                   # 详细使用文档
├── CLAUDE.md                    # AI 助手上下文文档（开发约定）
├── .streamlit/
│   └── secrets.toml             # 数据库配置（Streamlit secrets）
├── .env                         # 数据库配置（环境变量，备选）
├── assets/                      # 示例图片、logo
│   └── examples/                # 风格仿写示例笔记
├── data/
│   ├── public_dataset/          # 公开数据集存放目录
│   └── user_upload/             # 用户上传笔记临时目录
├── core/
│   ├── __init__.py
│   ├── llm.py                   # Ollama 统一调用封装
│   ├── prompts.py               # 所有提示词集中管理
│   ├── i18n.py                  # 国际化支持
│   └── sidebar.py               # 共享侧边栏组件
├── db/
│   ├── models.py                # 数据库模型（用户、聊天、笔记等）
│   ├── lover_models.py          # 陪聊AI数据库模型
│   ├── style_mimic_utils.py     # 风格仿写历史记录工具函数
│   └── evaluation_utils.py      # 智能评分历史记录工具函数
├── generator/
│   ├── __init__.py
│   ├── templates.py             # 50种小红书爆文模板
│   └── note_generator.py        # 一键生成完整笔记的主逻辑
├── style/
│   ├── __init__.py
│   ├── extractor.py             # 从单篇笔记提取风格
│   └── mimic.py                 # 风格迁移生成
├── evaluator/
│   ├── __init__.py
│   └── scorer.py                # LLM 自动打分（10个维度）
├── pages/
│   ├── 0_Login.py               # 登录/注册页面
│   ├── 1_Chat.py                # 智能对话页面
│   ├── 2_Generate.py            # 内容生成页面
│   ├── 3_Style_Mimic.py         # 风格仿写页面
│   ├── 4_Evaluator.py           # 智能评分页面
│   └── 7_Lover.py               # 专属陪聊AI页面
├── prompts/                     # 提示词模板（可热编辑，无需重启）
│   ├── system.txt               # 系统角色提示词
│   ├── generate_note.txt        # 笔记生成提示词
│   ├── style_extract.txt        # 风格特征提取提示词
│   ├── style_mimic.txt          # 风格模仿提示词
│   └── score_10d.txt            # 10维度评分提示词
```

## 功能说明 / Features

### 1. 账号系统
- **注册/登录**：每个用户完全独立
- **数据隔离**：聊天记录、生成笔记、陪聊AI记忆全部隔离
- **历史恢复**：下次登录，所有历史自动恢复

### 2. 智能对话 (Chat)
- **双模式切换**：
  - 通用对话模式：和AI随便聊人生、段子、情感、游戏、八卦
  - 小红书爆文顾问模式：精准选题、拆爆文、涨粉避坑、趋势预测
- 与本地大模型进行自然对话，可用于内容创作咨询、风格建议等
- **历史记录功能**：
  - 📜 查看所有历史对话，按日期分组显示
  - 🔍 搜索历史记录（支持关键词搜索）
  - 🎯 按模式筛选（全部/通用对话/小红书顾问）
  - 🗑️ 删除单条记录或清空所有历史

### 3. 内容生成 (Generate)
- 选择或自定义主题
- 从 50+ 种爆文模板中选择
- 一键生成完整的小红书风格笔记（包含标题、正文、话题标签、最佳发布时间、封面图提示词）
- **历史记录功能**：
  - 📜 查看所有生成记录，按日期分组显示
  - 🔍 搜索历史记录（支持关键词搜索）
  - 👁️ 点击"查看"按钮显示完整内容（标题、正文、标签等）
  - 🗑️ 删除单条记录或清空所有历史

### 4. 风格仿写 (Style Mimic)
- 输入参考笔记文本（上传文件或直接粘贴）
- 自动提取风格特征（语气、表情、分段、句长等）
- 基于提取的风格生成新内容
- 支持保存为示例模板，供后续使用
- **历史记录功能**：
  - 📜 查看所有仿写记录，按日期分组显示
  - 🔍 搜索历史记录（支持关键词搜索）
  - 👁️ 点击"查看"按钮显示完整内容（参考笔记和生成内容）
  - 🗑️ 删除单条记录或清空所有历史

### 5. 智能评分 (Evaluator)
对生成的内容进行 10 维度评估：
- 标题吸引力
- 开头吸睛度
- 情绪价值
- 种草力度
- 细节真实感
- 表情与语气温度
- 段落节奏
- 互动引导
- 话题契合度
- 封面提示词质量

支持 A/B 测试，对比两个版本的生成效果。

- **历史记录功能**：
  - 📜 查看所有评分记录，按日期分组显示
  - 🔍 搜索历史记录（支持关键词搜索）
  - 👁️ 点击"查看"按钮显示完整评分详情（A/B笔记和详细评分）
  - 📊 预览显示评分A和评分B的总分（/100）
  - 🗑️ 删除单条记录或清空所有历史

### 6. 专属陪聊AI (Lover)
- **8大数值系统**：好感度、心动值、醋坛子、护短值、黏人值、信任度、撒娇能量、暗恋值
- **关键词触发**：根据对话内容智能触发数值变化
- **每日奖励**：首次登录自动获得好感度+5、黏人值+15、撒娇能量回满
- **个性化性格**：根据数值动态调整AI性格表现
- **长期记忆**：完整保存聊天历史，永久存储
- **历史记录功能**：
  - 📜 查看所有聊天记录，按日期分组显示
  - 🔍 搜索历史记录（支持关键词搜索）
  - 🗑️ 删除单条记录或清空所有历史

## 注意事项 / Notes

1. **合规性**：本项目完全基于本地模型，不涉及任何网络爬虫或数据抓取
2. **模型要求**：推荐使用 deepseek-r1:7b 或 qwen2.5:7b 模型
3. **硬件要求**：
   - 至少 8GB RAM，推荐 16GB+
   - GPU 显存建议 4GB+（7B 模型可在较低配置下运行）
4. **数据隐私**：所有处理均在本地完成，不会上传任何数据
5. **数据库要求**：
   - 确保 PostgreSQL 服务正在运行
   - 确保数据库连接配置正确（`.streamlit/secrets.toml` 或 `.env`）
   - 首次运行会自动创建数据库表，无需手动创建
6. **依赖安装**：
   - 如果遇到模块导入错误，请确保已激活虚拟环境并安装所有依赖
   - Windows 用户可能需要设置 PowerShell 执行策略：`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

## 常见问题 / FAQ

### Q: 提示 "No module named 'sqlalchemy'" 或 "No module named 'bcrypt'"
**A:** 请确保：
1. 已激活虚拟环境（Windows: `.\venv\Scripts\Activate.ps1`）
2. 已运行 `pip install -r requirements.txt`
3. 如果使用 PowerShell，可能需要先运行：`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Q: 提示 "数据库未配置，无法登录"
**A:** 按以下步骤排查：

1. **测试数据库连接**：
   ```powershell
   python test_db_connection.py
   ```
   这会显示详细的连接错误信息。

2. **检查 PostgreSQL 服务**：
   - Windows: 打开"服务"管理器，查找 "postgresql" 服务，确保状态为"正在运行"
   - 或运行: `Get-Service postgresql*` 查看服务状态

3. **检查数据库是否存在**：
   ```sql
   -- 连接到 PostgreSQL
   psql -U postgres
   
   -- 列出所有数据库
   \l
   
   -- 如果 redbook_ai 不存在，创建它
   CREATE DATABASE redbook_ai;
   ```

4. **检查配置文件**：
   - 确认 `.streamlit/secrets.toml` 或 `.env` 文件存在
   - 确认配置中的用户名、密码、端口号正确
   - 默认配置：用户 `postgres`，密码 `123456`，端口 `5432`

5. **检查依赖是否安装**：
   ```powershell
   .\check_deps.ps1
   ```
   确保 `sqlalchemy` 和 `psycopg2-binary` 已安装。

### Q: 如何修改数据库密码？
**A:** 编辑 `.streamlit/secrets.toml` 或 `.env` 文件，修改 `password` 或 `DATABASE_URL` 中的密码部分。

### Q: 如何重置数据库？
**A:** 删除 PostgreSQL 中的 `redbook_ai` 数据库，然后重新创建。首次运行会自动创建所有表。

## 许可证 / License

本项目仅供学习和研究使用。
