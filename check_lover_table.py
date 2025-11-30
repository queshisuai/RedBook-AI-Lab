# 检查 lovers 表的实际结构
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

print("=" * 60)
print("Checking lovers table structure...")
print("=" * 60)
print()

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        # 检查表是否存在
        result = conn.execute(text("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'lovers'
            );
        """))
        table_exists = result.fetchone()[0]
        
        if not table_exists:
            print("[WARNING] lovers table does not exist!")
            print("The table will be created automatically on first use.")
        else:
            print("[OK] lovers table exists")
            print()
            
            # 获取所有列
            result = conn.execute(text("""
                SELECT column_name, data_type, character_maximum_length, column_default
                FROM information_schema.columns
                WHERE table_name = 'lovers'
                ORDER BY ordinal_position;
            """))
            
            columns = result.fetchall()
            print("Table columns:")
            print("-" * 60)
            for col in columns:
                col_name, data_type, max_len, default = col
                max_len_str = f"({max_len})" if max_len else ""
                default_str = f" DEFAULT {default}" if default else ""
                print(f"  - {col_name}: {data_type}{max_len_str}{default_str}")
            print("-" * 60)
            print()
            
            # 检查 ai_name 列
            has_ai_name = any(col[0] == 'ai_name' for col in columns)
            if has_ai_name:
                print("[OK] ai_name column exists")
            else:
                print("[ERROR] ai_name column does NOT exist!")
                print()
                print("Adding ai_name column...")
                try:
                    conn.execute(text("""
                        ALTER TABLE lovers 
                        ADD COLUMN ai_name VARCHAR(50) DEFAULT '小红';
                    """))
                    conn.commit()
                    print("[OK] Successfully added ai_name column")
                except Exception as e:
                    print(f"[ERROR] Failed to add column: {e}")
                    conn.rollback()
        
except Exception as e:
    print(f"[ERROR] Database connection failed: {e}")
    print()
    print("Please check:")
    print("1. PostgreSQL is running")
    print("2. Database credentials in .env or .streamlit/secrets.toml")
    print("3. Database 'redbook_ai' exists")

