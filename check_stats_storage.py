# 检查 stats 数据是否正确存储到数据库
import os
import sys
import json
from sqlalchemy import create_engine, text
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

print("=" * 60)
print("检查 lovers 表的 stats 数据存储")
print("=" * 60)
print()

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        # 检查表结构
        result = conn.execute(text("""
            SELECT column_name, data_type, udt_name
            FROM information_schema.columns
            WHERE table_name = 'lovers' AND column_name = 'stats';
        """))
        
        col_info = result.fetchone()
        if col_info:
            col_name, data_type, udt_name = col_info
            print(f"[OK] stats 列存在")
            print(f"   - 列名: {col_name}")
            print(f"   - 数据类型: {data_type}")
            print(f"   - UDT类型: {udt_name}")
            print()
        else:
            print("[ERROR] stats 列不存在！")
            print("需要添加 stats 列（JSON/JSONB 类型）")
            sys.exit(1)
        
        # 检查所有记录
        result = conn.execute(text("SELECT id, name, stats FROM lovers;"))
        records = result.fetchall()
        
        if not records:
            print("[INFO] lovers 表中没有记录")
        else:
            print(f"[INFO] 找到 {len(records)} 条记录")
            print()
            print("记录详情:")
            print("-" * 60)
            for record in records:
                record_id, name, stats = record
                print(f"ID: {record_id}, 名字: {name}")
                print(f"  stats 类型: {type(stats)}")
                print(f"  stats 值: {stats}")
                if stats:
                    if isinstance(stats, dict):
                        print(f"  stats 内容: {json.dumps(stats, ensure_ascii=False, indent=2)}")
                    elif isinstance(stats, str):
                        try:
                            parsed = json.loads(stats)
                            print(f"  stats 内容（解析后）: {json.dumps(parsed, ensure_ascii=False, indent=2)}")
                        except:
                            print(f"  stats 是字符串但无法解析为 JSON")
                else:
                    print(f"  [WARNING] stats 为空或 None")
                print("-" * 60)
        
except Exception as e:
    print(f"[ERROR] 检查失败: {e}")
    import traceback
    traceback.print_exc()

