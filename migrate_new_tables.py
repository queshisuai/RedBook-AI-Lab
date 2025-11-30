"""
迁移脚本：创建风格仿写和智能评分表
"""
import sys
import io

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from db.models import engine, Base, StyleMimic, Evaluation
from sqlalchemy import inspect  # type: ignore

def migrate():
    """创建新表"""
    if engine is None:
        print("❌ 数据库连接失败，无法执行迁移")
        return
    
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    print("开始迁移...")
    print(f"现有表: {', '.join(existing_tables)}")
    
    # 直接使用 Base.metadata.create_all 创建所有表（包括新添加的）
    # SQLAlchemy 会自动检测哪些表已存在，只创建不存在的表
    try:
        print("\n创建所有缺失的表...")
        Base.metadata.create_all(engine)
        print("✓ 表创建命令执行成功")
        
        # 再次检查表
        inspector = inspect(engine)
        new_tables = inspector.get_table_names()
        print(f"\n所有表: {', '.join(new_tables)}")
        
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
    
    print("\n迁移完成！")

if __name__ == "__main__":
    migrate()

