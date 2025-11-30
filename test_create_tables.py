"""
测试创建新表
"""
import sys
import io

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("正在导入数据库模型...")
from db.models import engine, Base, StyleMimic, Evaluation
from sqlalchemy import inspect

if engine is None:
    print("❌ 数据库连接失败，无法创建表")
    sys.exit(1)

print("✓ 数据库连接成功")
print("\n检查现有表...")
inspector = inspect(engine)
existing_tables = inspector.get_table_names()
print(f"现有表: {', '.join(existing_tables)}")

print("\n开始创建新表...")
try:
    # 创建所有表（包括新添加的）
    Base.metadata.create_all(engine)
    print("✓ 表创建命令执行成功")
    
    # 再次检查表
    print("\n检查创建后的表...")
    inspector = inspect(engine)
    new_tables = inspector.get_table_names()
    print(f"所有表: {', '.join(new_tables)}")
    
    if 'style_mimics' in new_tables:
        print("✓ style_mimics 表已存在")
    else:
        print("✗ style_mimics 表未创建")
    
    if 'evaluations' in new_tables:
        print("✓ evaluations 表已存在")
    else:
        print("✗ evaluations 表未创建")
        
except Exception as e:
    print(f"✗ 创建表失败: {e}")
    import traceback
    traceback.print_exc()

