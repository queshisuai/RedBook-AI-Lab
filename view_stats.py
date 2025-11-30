# 查看和修改 lovers 表的 stats 数据
import os
import sys
import json
from sqlalchemy import create_engine, text  # type: ignore
from dotenv import load_dotenv  # type: ignore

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
print("查看和修改 lovers 表的 stats 数据")
print("=" * 70)
print()

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        # 查看所有记录
        result = conn.execute(text("""
            SELECT 
                id,
                name,
                gender,
                ai_name,
                stats
            FROM lovers
            ORDER BY id;
        """))
        
        records = result.fetchall()
        
        if not records:
            print("[INFO] lovers 表中没有记录")
        else:
            print(f"[INFO] 找到 {len(records)} 条记录\n")
            
            for record in records:
                record_id, name, gender, ai_name, stats = record
                print(f"{'='*70}")
                print(f"ID: {record_id}")
                print(f"名字: {name}")
                print(f"性别: {gender}")
                print(f"AI名字: {ai_name}")
                print(f"\n当前 stats 数值:")
                print("-" * 70)
                
                if stats:
                    if isinstance(stats, dict):
                        stats_dict = stats
                    elif isinstance(stats, str):
                        try:
                            stats_dict = json.loads(stats)
                        except:
                            stats_dict = {}
                    else:
                        stats_dict = {}
                    
                    # 显示所有8个数值
                    stat_names = ["好感度", "心动值", "醋坛子", "护短值", "黏人值", "信任度", "撒娇能量", "暗恋值"]
                    for stat_name in stat_names:
                        value = stats_dict.get(stat_name, 0)
                        print(f"  {stat_name:8s}: {value:3d}/100")
                    
                    print("-" * 70)
                    print(f"\n完整 JSON:")
                    print(json.dumps(stats_dict, ensure_ascii=False, indent=2))
                else:
                    print("  [WARNING] stats 为空")
                
                print(f"{'='*70}\n")
        
        # 提供修改示例
        print("\n" + "=" * 70)
        print("如何修改 stats 数据:")
        print("=" * 70)
        print()
        print("方法1: 使用 SQL 直接修改（推荐）")
        print("-" * 70)
        print("在 PostgreSQL 客户端中执行以下 SQL:")
        print()
        print("-- 修改所有数值")
        print("UPDATE lovers")
        print("SET stats = '{")
        print('    "好感度": 100,')
        print('    "心动值": 100,')
        print('    "醋坛子": 50,')
        print('    "护短值": 80,')
        print('    "黏人值": 70,')
        print('    "信任度": 90,')
        print('    "撒娇能量": 100,')
        print('    "暗恋值": 60')
        print("}'::json")
        print("WHERE id = 2;  -- 替换为实际的 id")
        print()
        print("方法2: 使用 Python 脚本修改")
        print("-" * 70)
        print("可以修改此脚本，添加 UPDATE 语句来更新数据")
        print()
        print("=" * 70)
        
except Exception as e:
    print(f"[ERROR] 操作失败: {e}")
    import traceback
    traceback.print_exc()

