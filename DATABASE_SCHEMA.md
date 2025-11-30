# 数据库表结构说明

## 概述

本项目使用 PostgreSQL 数据库，所有数据**完全按账号隔离存储**。每个用户只能访问自己的数据。

---

## 表结构详解

### 1. `users` 表 - 用户账号表

**用途**：存储所有注册用户的账号信息

**字段结构**：
```sql
id              INTEGER (主键)      -- 用户唯一ID
username        VARCHAR(50)         -- 用户名（唯一，不可重复）
password_hash   VARCHAR(128)        -- 密码哈希值（bcrypt加密）
created_at      TIMESTAMP           -- 账号创建时间
```

**数据隔离**：每个用户有独立的 `id`，其他表通过 `user_id` 外键关联

**示例数据**：
```
id | username | password_hash                    | created_at
---|----------|----------------------------------|-------------------
1  | alice    | $2b$12$...                      | 2024-01-01 10:00:00
2  | bob      | $2b$12$...                      | 2024-01-02 11:00:00
```

---

### 2. `chat_messages` 表 - 聊天消息表

**用途**：存储用户在"AI智能聊天室"页面的所有聊天记录

**字段结构**：
```sql
id          INTEGER (主键)      -- 消息唯一ID
user_id     INTEGER (外键)      -- 关联 users.id（标识消息属于哪个用户）
mode        VARCHAR(20)         -- 聊天模式："general"（通用对话）或 "redbook"（小红书专家）
role        VARCHAR(20)         -- 消息角色："user"（用户）或 "assistant"（AI）
content     TEXT                -- 消息内容
model       VARCHAR(100)        -- 使用的AI模型名称（如 "llama3.1:8b"）
created_at  TIMESTAMP           -- 消息创建时间
```

**数据隔离**：通过 `user_id` 字段关联到 `users` 表，每个用户只能看到自己的聊天记录

**示例数据**：
```
id | user_id | mode    | role      | content              | model          | created_at
---|---------|---------|-----------|----------------------|----------------|-------------------
1  | 1       | general | user      | 你好                 | llama3.1:8b    | 2024-01-01 10:01:00
2  | 1       | general | assistant | 你好！很高兴认识你    | llama3.1:8b    | 2024-01-01 10:01:05
3  | 2       | redbook | user      | 如何写爆款标题？      | qwen2.5:7b     | 2024-01-02 11:01:00
```

**查询示例**：
```sql
-- 查看用户 alice 的所有聊天记录
SELECT * FROM chat_messages 
WHERE user_id = (SELECT id FROM users WHERE username = 'alice');

-- 查看用户 bob 的小红书专家模式聊天记录
SELECT * FROM chat_messages 
WHERE user_id = (SELECT id FROM users WHERE username = 'bob') 
  AND mode = 'redbook';
```

---

### 3. `notes` 表 - 生成笔记表

**用途**：存储用户在"内容生成"页面生成的所有小红书笔记

**字段结构**：
```sql
id          INTEGER (主键)      -- 笔记唯一ID
user_id     INTEGER (外键)      -- 关联 users.id（标识笔记属于哪个用户）
title       TEXT                -- 笔记标题
content     TEXT                -- 笔记正文内容
product     VARCHAR(200)        -- 产品/主题名称
created_at  TIMESTAMP           -- 笔记创建时间
```

**数据隔离**：通过 `user_id` 字段关联到 `users` 表，每个用户只能看到自己生成的笔记

**示例数据**：
```
id | user_id | title                    | content              | product    | created_at
---|---------|--------------------------|----------------------|------------|-------------------
1  | 1       | 超好用的护肤品推荐        | 最近用了...          | 面霜       | 2024-01-01 12:00:00
2  | 2       | 美食探店分享              | 今天去了...          | 餐厅       | 2024-01-02 13:00:00
```

**查询示例**：
```sql
-- 查看用户 alice 生成的所有笔记
SELECT * FROM notes 
WHERE user_id = (SELECT id FROM users WHERE username = 'alice');

-- 查看用户 bob 关于"面霜"的笔记
SELECT * FROM notes 
WHERE user_id = (SELECT id FROM users WHERE username = 'bob') 
  AND product LIKE '%面霜%';
```

---

### 4. `companions` 表 - 旧版陪聊AI表（已废弃）

**用途**：旧版"专属情感陪聊AI助手"的数据存储（已被 `lovers` 表替代）

**字段结构**：
```sql
id          INTEGER (主键)      -- 记录唯一ID
user_id     INTEGER (外键)      -- 关联 users.id（唯一，一个用户只有一个陪聊AI）
name        VARCHAR(50)         -- AI名字（默认"小红"）
mood        FLOAT               -- 心情值（0-100，默认75.0）
memory      JSON                -- 聊天历史记忆 [{"role":..., "content":...}]
personality TEXT                 -- 性格描述
```

**注意**：此表已被 `lovers` 表替代，新版本使用 `lovers` 表

---

### 5. `lovers` 表 - 新版陪聊AI表（当前使用）

**用途**：存储"专属陪聊AI"页面的所有数据，包括8大数值系统和完整聊天历史

**字段结构**：
```sql
id              INTEGER (主键)      -- 记录唯一ID
name            VARCHAR(50)         -- 用户名字（唯一，不可重复）
gender          VARCHAR(10)         -- 用户性别："男"、"女"、"神秘"
ai_name         VARCHAR(50)         -- 陪聊AI的名字（默认"小红"）
create_date     TIMESTAMP           -- 创建日期
last_login      TIMESTAMP           -- 最后登录时间
stats           JSON                -- 8大数值系统（JSON格式）
chat_history    JSON                -- 完整聊天历史（JSON格式）
```

**stats JSON 结构**：
```json
{
  "好感度": 50,      // 0-100
  "心动值": 30,      // 0-100
  "醋坛子": 20,      // 0-100
  "护短值": 40,      // 0-100
  "黏人值": 35,      // 0-100
  "信任度": 25,      // 0-100
  "撒娇能量": 100,   // 0-100
  "暗恋值": 15       // 0-100
}
```

**chat_history JSON 结构**：
```json
[
  {"role": "user", "content": "你好"},
  {"role": "assistant", "content": "你好！很高兴认识你～"},
  ...
]
```

**数据隔离**：通过 `name` 字段唯一标识，每个用户名字对应一个独立的陪聊AI记录

**示例数据**：
```
id | name  | gender | ai_name | create_date          | last_login            | stats                    | chat_history
---|-------|--------|---------|----------------------|----------------------|--------------------------|------------------
1  | alice | 女     | 小红    | 2024-01-01 10:00:00  | 2024-01-03 15:00:00  | {"好感度":50,...}        | [{"role":"user",...}]
2  | bob   | 男     | 小美    | 2024-01-02 11:00:00  | 2024-01-03 16:00:00  | {"好感度":60,...}        | [{"role":"user",...}]
```

**查询示例**：
```sql
-- 查看用户 alice 的陪聊AI数据
SELECT * FROM lovers WHERE name = 'alice';

-- 查看所有用户的 stats 数值
SELECT 
    name,
    stats->>'好感度' as 好感度,
    stats->>'心动值' as 心动值,
    stats->>'撒娇能量' as 撒娇能量
FROM lovers;

-- 修改用户 alice 的 stats
UPDATE lovers
SET stats = '{"好感度": 100, "心动值": 100, ...}'::json
WHERE name = 'alice';
```

---

## 数据隔离机制

### 所有表都通过 `user_id` 或 `name` 字段实现数据隔离：

1. **`users` 表**：每个用户有独立的 `id`
2. **`chat_messages` 表**：通过 `user_id` 关联到 `users.id`
3. **`notes` 表**：通过 `user_id` 关联到 `users.id`
4. **`companions` 表**：通过 `user_id` 关联到 `users.id`（已废弃）
5. **`lovers` 表**：通过 `name` 字段唯一标识（独立于 users 表）

### 应用层数据隔离：

- 所有查询都通过 `user_id` 或 `name` 过滤
- 用户登录后，只能访问自己的数据
- 前端页面自动过滤，不会显示其他用户的数据

---

## 表关系图

```
users (用户账号)
  ├── chat_messages (聊天记录) [通过 user_id 关联]
  ├── notes (生成笔记) [通过 user_id 关联]
  └── companions (旧版陪聊AI) [通过 user_id 关联，已废弃]

lovers (新版陪聊AI) [独立表，通过 name 字段标识]
```

---

## 常用 SQL 查询

### 查看所有用户及其数据统计
```sql
SELECT 
    u.id,
    u.username,
    u.created_at,
    COUNT(DISTINCT cm.id) as chat_count,
    COUNT(DISTINCT n.id) as note_count,
    CASE WHEN c.id IS NOT NULL THEN 'Yes' ELSE 'No' END as has_companion
FROM users u
LEFT JOIN chat_messages cm ON u.id = cm.user_id
LEFT JOIN notes n ON u.id = n.user_id
LEFT JOIN companions c ON u.id = c.user_id
GROUP BY u.id, u.username, u.created_at, c.id;
```

### 查看特定用户的所有数据
```sql
-- 假设用户名为 'alice'
SET @username = 'alice';

-- 用户基本信息
SELECT * FROM users WHERE username = @username;

-- 聊天记录
SELECT * FROM chat_messages 
WHERE user_id = (SELECT id FROM users WHERE username = @username)
ORDER BY created_at DESC;

-- 生成笔记
SELECT * FROM notes 
WHERE user_id = (SELECT id FROM users WHERE username = @username)
ORDER BY created_at DESC;

-- 陪聊AI数据
SELECT * FROM lovers WHERE name = @username;
```

### 清理测试数据
```sql
-- 删除用户及其所有关联数据（谨慎使用！）
DELETE FROM chat_messages WHERE user_id = 1;
DELETE FROM notes WHERE user_id = 1;
DELETE FROM companions WHERE user_id = 1;
DELETE FROM users WHERE id = 1;
DELETE FROM lovers WHERE name = 'test_user';
```

---

## 注意事项

1. **`lovers` 表独立于 `users` 表**：`lovers` 表使用 `name` 字段而不是 `user_id`，所以它不直接关联到 `users` 表
2. **`companions` 表已废弃**：新版本使用 `lovers` 表，`companions` 表保留是为了兼容旧数据
3. **JSON 字段查询**：`stats` 和 `chat_history` 是 JSON 类型，需要使用 PostgreSQL 的 JSON 操作符查询
4. **数据备份**：建议定期备份数据库，特别是 `chat_history` 和 `memory` 字段包含重要对话历史

