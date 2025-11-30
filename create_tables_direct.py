"""
直接创建表的脚本（使用SQL）
"""
import sys
import io

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from db.models import engine, SessionLocal
from sqlalchemy import text, inspect  # type: ignore

def create_tables():
    """直接使用SQL创建表"""
    if engine is None:
        print("❌ 数据库连接失败，无法创建表")
        return
    
    db = SessionLocal()
    try:
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        print("开始创建表...")
        print(f"现有表: {', '.join(existing_tables)}")
        
        # 创建风格仿写表
        if 'style_mimics' not in existing_tables:
            print("\n创建 style_mimics 表...")
            db.execute(text("""
                CREATE TABLE style_mimics (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id),
                    reference_note TEXT NOT NULL,
                    style_features TEXT,
                    generated_content TEXT NOT NULL,
                    product VARCHAR(200),
                    template VARCHAR(100),
                    model VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            db.execute(text("CREATE INDEX idx_style_mimics_user_id ON style_mimics(user_id)"))
            db.execute(text("CREATE INDEX idx_style_mimics_created_at ON style_mimics(created_at)"))
            db.commit()
            print("✓ style_mimics 表创建成功")
        else:
            print("✓ style_mimics 表已存在")
        
        # 创建智能评分表
        if 'evaluations' not in existing_tables:
            print("\n创建 evaluations 表...")
            db.execute(text("""
                CREATE TABLE evaluations (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id),
                    product VARCHAR(200),
                    note_a TEXT,
                    note_b TEXT,
                    score_a JSONB,
                    score_b JSONB,
                    template_a VARCHAR(100),
                    template_b VARCHAR(100),
                    style_option_a VARCHAR(50),
                    style_option_b VARCHAR(50),
                    style_features_a TEXT,
                    style_features_b TEXT,
                    model VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            db.execute(text("CREATE INDEX idx_evaluations_user_id ON evaluations(user_id)"))
            db.execute(text("CREATE INDEX idx_evaluations_created_at ON evaluations(created_at)"))
            db.commit()
            print("✓ evaluations 表创建成功")
        else:
            print("✓ evaluations 表已存在")
        
        # 验证
        inspector = inspect(engine)
        all_tables = inspector.get_table_names()
        print(f"\n所有表: {', '.join(all_tables)}")
        
        if 'style_mimics' in all_tables and 'evaluations' in all_tables:
            print("\n✓ 所有表创建成功！")
        else:
            print("\n✗ 部分表未创建")
            
    except Exception as e:
        db.rollback()
        print(f"✗ 创建表失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    create_tables()

