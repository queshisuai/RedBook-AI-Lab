# 数据库迁移脚本：为 lovers 表添加 ai_name 列
"""
如果遇到 "unexpected keyword argument 'ai_name'" 错误，运行此脚本更新数据库表结构
"""
import os
import sys
from sqlalchemy import create_engine, text  # type: ignore
from dotenv import load_dotenv  # type: ignore

# 设置 Windows 控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 加载配置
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

print("=" * 50)
print("数据库迁移：为 lovers 表添加 ai_name 列")
print("=" * 50)
print()

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        # 检查列是否存在
        result = conn.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='lovers' AND column_name='ai_name';
        """))
        
        if result.fetchone():
            print("[OK] ai_name column already exists, no migration needed")
        else:
            print("Adding ai_name column...")
            # 添加列
            conn.execute(text("""
                ALTER TABLE lovers 
                ADD COLUMN ai_name VARCHAR(50) DEFAULT '小红';
            """))
            conn.commit()
            print("[OK] Successfully added ai_name column")
            
            # 为现有记录设置默认值
            conn.execute(text("""
                UPDATE lovers 
                SET ai_name = '小红' 
                WHERE ai_name IS NULL;
            """))
            conn.commit()
            print("[OK] Set default AI name for existing records")
        
        print()
        print("=" * 50)
        print("Migration completed!")
        print("=" * 50)
        
except Exception as e:
    print(f"[ERROR] Migration failed: {e}")
    print()
    print("可能的原因：")
    print("1. 数据库连接失败")
    print("2. 表不存在（首次运行会自动创建）")
    print("3. 权限不足")

