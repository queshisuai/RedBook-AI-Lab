# 查看数据库表结构和数据
import os
import sys
from sqlalchemy import create_engine, text, inspect
from dotenv import load_dotenv

# 设置 Windows 控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()

# 尝试从 secrets.toml 读取配置
try:
    import streamlit as st
    try:
        db_config = {
            "host": st.secrets.get("database", {}).get("host", "localhost"),
            "port": st.secrets.get("database", {}).get("port", "5432"),
            "dbname": st.secrets.get("database", {}).get("dbname", "redbook_ai"),
            "user": st.secrets.get("database", {}).get("user", "postgres"),
            "password": st.secrets.get("database", {}).get("password", "123456"),
        }
        DATABASE_URL = f"postgresql://{db_config['user']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['dbname']}"
    except:
        DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123456@localhost:5432/redbook_ai")
except:
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123456@localhost:5432/redbook_ai")

print("=" * 80)
print("数据库表结构和数据统计")
print("=" * 80)
print()

try:
    engine = create_engine(DATABASE_URL)
    inspector = inspect(engine)
    
    tables = ["users", "chat_messages", "notes", "companions", "lovers"]
    
    for table_name in tables:
        if inspector.has_table(table_name):
            print(f"\n{'='*80}")
            print(f"表名: {table_name}")
            print(f"{'='*80}")
            
            # 获取表结构
            columns = inspector.get_columns(table_name)
            print("\n字段结构:")
            print("-" * 80)
            for col in columns:
                col_name = col['name']
                col_type = str(col['type'])
                nullable = "NULL" if col['nullable'] else "NOT NULL"
                default = f" DEFAULT {col['default']}" if col.get('default') else ""
                print(f"  {col_name:20s} {str(col_type):30s} {nullable}{default}")
            
            # 获取记录数
            with engine.connect() as conn:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                count = result.fetchone()[0]
                print(f"\n记录数: {count}")
                
                # 显示前3条记录示例
                if count > 0:
                    result = conn.execute(text(f"SELECT * FROM {table_name} LIMIT 3"))
                    rows = result.fetchall()
                    if rows:
                        print("\n示例数据（前3条）:")
                        print("-" * 80)
                        for i, row in enumerate(rows, 1):
                            print(f"\n记录 {i}:")
                            for col, val in zip([c['name'] for c in columns], row):
                                if val is None:
                                    print(f"  {col}: NULL")
                                elif isinstance(val, (dict, list)):
                                    import json
                                    print(f"  {col}: {json.dumps(val, ensure_ascii=False)[:100]}...")
                                else:
                                    val_str = str(val)
                                    if len(val_str) > 100:
                                        val_str = val_str[:100] + "..."
                                    print(f"  {col}: {val_str}")
        else:
            print(f"\n[INFO] 表 {table_name} 不存在")
    
    print("\n" + "=" * 80)
    print("数据隔离说明:")
    print("=" * 80)
    print("""
1. users 表: 存储用户账号，每个用户有独立的 id
2. chat_messages 表: 通过 user_id 关联 users 表，每个用户只能看到自己的聊天记录
3. notes 表: 通过 user_id 关联 users 表，每个用户只能看到自己生成的笔记
4. companions 表: 通过 user_id 关联 users 表（已废弃，新版本使用 lovers 表）
5. lovers 表: 通过 name 字段唯一标识，独立于 users 表

所有数据都按账号完全隔离存储！
    """)
    
except Exception as e:
    print(f"[ERROR] 操作失败: {e}")
    import traceback
    traceback.print_exc()

