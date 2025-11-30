# 测试 lovers 表数据读取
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

print("=" * 70)
print("测试 lovers 表数据读取")
print("=" * 70)
print()

try:
    # 方法1：使用 SQLAlchemy ORM
    print("[方法1] 使用 SQLAlchemy ORM 读取数据")
    print("-" * 70)
    try:
        from db.lover_models import SessionLocal, Lover
        db = SessionLocal()
        lovers = db.query(Lover).all()
        print(f"找到 {len(lovers)} 条记录")
        for lover in lovers:
            print(f"\nID: {lover.id}")
            print(f"  名字: {lover.name}")
            print(f"  性别: {lover.gender}")
            print(f"  AI名字: {lover.ai_name}")
            print(f"  创建日期: {lover.create_date}")
            print(f"  最后登录: {lover.last_login}")
            print(f"  Stats: {lover.stats}")
            print(f"  Chat History 类型: {type(lover.chat_history)}")
            print(f"  Chat History 长度: {len(lover.chat_history) if lover.chat_history else 0}")
            if lover.chat_history:
                print(f"  Chat History 内容（前3条）:")
                for i, msg in enumerate(lover.chat_history[:3], 1):
                    print(f"    {i}. {msg.get('role', 'unknown')}: {msg.get('content', '')[:50]}...")
        db.close()
        print()
    except Exception as e:
        print(f"❌ ORM 读取失败: {e}")
        import traceback
        traceback.print_exc()
        print()
    
    # 方法2：使用原始 SQL
    print("[方法2] 使用原始 SQL 读取数据")
    print("-" * 70)
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM lovers;"))
        rows = result.fetchall()
        print(f"找到 {len(rows)} 条记录")
        for row in rows:
            print(f"\nID: {row[0]}")
            print(f"  名字: {row[1]}")
            print(f"  性别: {row[2]}")
            print(f"  AI名字: {row[7] if len(row) > 7 else 'N/A'}")
            print(f"  创建日期: {row[3]}")
            print(f"  最后登录: {row[4]}")
            print(f"  Stats 类型: {type(row[5])}")
            print(f"  Stats 值: {row[5]}")
            print(f"  Chat History 类型: {type(row[6])}")
            print(f"  Chat History 值: {row[6]}")
            if row[6]:
                if isinstance(row[6], list):
                    print(f"  Chat History 长度: {len(row[6])}")
                    for i, msg in enumerate(row[6][:3], 1):
                        print(f"    {i}. {msg}")
                elif isinstance(row[6], str):
                    try:
                        parsed = json.loads(row[6])
                        print(f"  Chat History 长度（解析后）: {len(parsed)}")
                        for i, msg in enumerate(parsed[:3], 1):
                            print(f"    {i}. {msg}")
                    except:
                        print(f"  Chat History 无法解析为 JSON")
    print()
    
    # 方法3：测试 get_or_create_lover 函数
    print("[方法3] 测试 get_or_create_lover 函数")
    print("-" * 70)
    try:
        from db.lover_models import get_or_create_lover
        if lovers:
            test_name = lovers[0].name
            test_gender = lovers[0].gender
            test_ai_name = lovers[0].ai_name or "小红"
            print(f"测试获取: name={test_name}, gender={test_gender}, ai_name={test_ai_name}")
            result = get_or_create_lover(test_name, test_gender, test_ai_name)
            print(f"✅ 函数返回成功")
            print(f"  返回类型: {type(result)}")
            print(f"  返回的键: {list(result.keys()) if isinstance(result, dict) else 'N/A'}")
            print(f"  Chat History 长度: {len(result.get('chat_history', []))}")
            print(f"  Chat History 内容: {result.get('chat_history', [])[:2]}")
        else:
            print("⚠️ 数据库中没有记录，无法测试")
    except Exception as e:
        print(f"❌ 函数测试失败: {e}")
        import traceback
        traceback.print_exc()
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

