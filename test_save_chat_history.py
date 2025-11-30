# 测试保存聊天记录到数据库
import os
import sys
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
print("测试保存聊天记录到数据库")
print("=" * 70)
print()

try:
    from db.lover_models import SessionLocal, Lover, update_lover
    
    db = SessionLocal()
    try:
        # 获取第一个 lover 记录
        lover = db.query(Lover).first()
        if not lover:
            print("❌ 数据库中没有 lover 记录")
            sys.exit(1)
        
        print(f"找到记录: ID={lover.id}, Name={lover.name}")
        print(f"当前 chat_history: {lover.chat_history}")
        print(f"当前 chat_history 类型: {type(lover.chat_history)}")
        print(f"当前 chat_history 长度: {len(lover.chat_history) if lover.chat_history else 0}")
        print()
        
        # 测试保存聊天记录
        test_chat_history = [
            {"role": "user", "content": "测试消息1"},
            {"role": "assistant", "content": "测试回复1"},
            {"role": "user", "content": "测试消息2"},
            {"role": "assistant", "content": "测试回复2"}
        ]
        
        print("准备保存测试聊天记录...")
        print(f"测试数据: {test_chat_history}")
        print()
        
        # 更新 lover 数据
        lover_dict = {
            "id": lover.id,
            "name": lover.name,
            "gender": lover.gender,
            "ai_name": lover.ai_name,
            "stats": lover.stats if lover.stats else {},
            "chat_history": test_chat_history
        }
        
        print("调用 update_lover...")
        update_lover(lover_dict)
        print("✅ update_lover 调用成功")
        print()
        
        # 重新查询验证
        db.refresh(lover)
        print("重新查询数据库...")
        saved_lover = db.query(Lover).filter(Lover.id == lover.id).first()
        
        if saved_lover:
            print(f"✅ 查询成功")
            print(f"保存后的 chat_history: {saved_lover.chat_history}")
            print(f"保存后的 chat_history 类型: {type(saved_lover.chat_history)}")
            print(f"保存后的 chat_history 长度: {len(saved_lover.chat_history) if saved_lover.chat_history else 0}")
            
            if saved_lover.chat_history == test_chat_history:
                print("✅ 聊天记录保存成功！数据匹配")
            else:
                print("⚠️ 聊天记录保存了，但数据不匹配")
                print(f"期望: {test_chat_history}")
                print(f"实际: {saved_lover.chat_history}")
        else:
            print("❌ 重新查询失败")
        
    finally:
        db.close()
    
    # 使用原始 SQL 验证
    print()
    print("=" * 70)
    print("使用原始 SQL 验证")
    print("=" * 70)
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT id, name, chat_history FROM lovers WHERE id = :id"), {"id": lover.id})
        row = result.fetchone()
        if row:
            print(f"ID: {row[0]}")
            print(f"Name: {row[1]}")
            print(f"Chat History (原始): {row[2]}")
            print(f"Chat History 类型: {type(row[2])}")
            if row[2]:
                print(f"Chat History 长度: {len(row[2])}")
        
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()

