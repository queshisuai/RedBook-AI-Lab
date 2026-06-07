# db/lover_models.py
"""
陪聊AI数据库模型和工具函数
使用 PostgreSQL 存储 lover 数据
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON  # type: ignore
from sqlalchemy.orm import sessionmaker, declarative_base  # type: ignore
from sqlalchemy.sql import func  # type: ignore
from datetime import datetime, date
import os
import json

# 尝试从 secrets.toml 读取配置（Streamlit）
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
        # 如果 secrets.toml 不存在，使用环境变量
        from dotenv import load_dotenv  # type: ignore
        load_dotenv()
        DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123456@localhost:5432/redbook_ai")
except:
    # 非 Streamlit 环境，使用环境变量
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123456@localhost:5432/redbook_ai")

# 创建引擎和会话
try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
except Exception as e:
    # 如果数据库连接失败，创建一个占位引擎（延迟连接）
    engine = None
    SessionLocal = None
    print(f"警告: 数据库连接失败: {e}")

Base = declarative_base()


class Lover(Base):
    """陪聊AI数据模型"""
    __tablename__ = "lovers"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, unique=True, nullable=False)  # 关联 users.id（外键，唯一，一个用户一个lover）
    name = Column(String(50), nullable=False)  # 用户输入的名字（显示用）
    gender = Column(String(10), nullable=False)  # 男/女/神秘
    ai_name = Column(String(50), default="小红")  # 陪聊AI的名字
    create_date = Column(DateTime, server_default=func.now(), nullable=False)  # 创建日期
    last_login = Column(DateTime, nullable=True)  # 最后登录时间
    stats = Column(JSON, default=lambda: {})  # 8大数值（JSONB）
    chat_history = Column(JSON, default=lambda: [])  # 聊天历史（JSONB）
    learned_content = Column(JSON, default=lambda: [])  # 学习内容（JSONB，存储用户教给AI的内容）


def init_tables():
    """初始化数据库表（如果不存在则创建，如果存在则确保结构最新）"""
    if engine is not None:
        try:
            # 创建所有表（如果不存在）
            Base.metadata.create_all(engine)
            
            # 检查并添加缺失的列（如果表已存在但缺少新列）
            from sqlalchemy import text, inspect as sql_inspect  # type: ignore
            inspector = sql_inspect(engine)
            
            if inspector.has_table("lovers"):
                # 获取现有列
                existing_columns = [col['name'] for col in inspector.get_columns("lovers")]
                
                # 检查 ai_name 列是否存在
                if 'ai_name' not in existing_columns:
                    try:
                        with engine.connect() as conn:
                            conn.execute(text("""
                                ALTER TABLE lovers 
                                ADD COLUMN IF NOT EXISTS ai_name VARCHAR(50) DEFAULT '小红';
                            """))
                            conn.commit()
                            print("已添加 ai_name 列到 lovers 表")
                    except Exception as e:
                        print(f"添加 ai_name 列时出错（可能已存在）: {e}")
                
                # 检查 learned_content 列是否存在
                if 'learned_content' not in existing_columns:
                    try:
                        with engine.connect() as conn:
                            conn.execute(text("""
                                ALTER TABLE lovers 
                                ADD COLUMN IF NOT EXISTS learned_content JSON DEFAULT '[]';
                            """))
                            conn.commit()
                            print("已添加 learned_content 列到 lovers 表")
                    except Exception as e:
                        print(f"添加 learned_content 列时出错（可能已存在）: {e}")
                
                # 检查 user_id 列是否存在（关键：关联 users.id）
                if 'user_id' not in existing_columns:
                    try:
                        with engine.connect() as conn:
                            # 先添加 user_id 列（允许NULL，因为已有数据）
                            conn.execute(text("""
                                ALTER TABLE lovers 
                                ADD COLUMN IF NOT EXISTS user_id INTEGER;
                            """))
                            conn.commit()
                            
                            # 尝试为已有记录设置 user_id（如果 users 表中有对应记录）
                            # 注意：这里需要手动匹配，或者设置为 NULL 让用户重新创建
                            conn.execute(text("""
                                UPDATE lovers 
                                SET user_id = (
                                    SELECT id FROM users 
                                    WHERE users.username = lovers.name 
                                    LIMIT 1
                                )
                                WHERE user_id IS NULL;
                            """))
                            
                            # 添加唯一约束
                            try:
                                conn.execute(text("""
                                    ALTER TABLE lovers 
                                    ADD CONSTRAINT lovers_user_id_unique UNIQUE (user_id);
                                """))
                            except:
                                pass  # 约束可能已存在
                            
                            # 如果 user_id 仍然为 NULL，设置为 NOT NULL 会失败，所以先不设置
                            conn.commit()
                            print("已添加 user_id 列到 lovers 表")
                    except Exception as e:
                        print(f"添加 user_id 列时出错: {e}")
                
            
        except Exception as e:
            print(f"警告: 创建数据库表失败: {e}")


def get_or_create_lover(user_id: int, name: str, gender: str, ai_name: str = "小红") -> dict:
    """
    获取或创建 lover 记录
    
    Args:
        user_id: 登录用户的ID（关联 users.id）
        name: 用户输入的名字（显示用）
        gender: 性别（男/女/神秘）
        ai_name: 陪聊AI的名字（默认"小红"）
    
    Returns:
        lover 字典，包含所有字段
    """
    if SessionLocal is None:
        raise Exception("数据库未配置，请检查 DATABASE_URL 环境变量或 secrets.toml 配置")
    db = SessionLocal()
    try:
        # 使用 user_id 查找现有记录（关键改进：通过 user_id 关联）
        lover = db.query(Lover).filter(Lover.user_id == user_id).first()
        
        if lover:
            # 更新最后登录时间
            lover.last_login = datetime.now()
            db.commit()
            db.refresh(lover)
            
            # 检查是否今日首次登录
            today = date.today()
            last_login_date = lover.last_login.date() if lover.last_login else None
            
            if last_login_date != today:
                # 每日首次登录奖励
                stats = lover.stats if lover.stats else {}
                stats.setdefault("好感度", 0)
                stats.setdefault("黏人值", 0)
                stats["好感度"] = min(100, stats.get("好感度", 0) + 5)
                stats["黏人值"] = min(100, stats.get("黏人值", 0) + 15)
                stats["撒娇能量"] = 100  # 回满
                lover.stats = stats
                lover.last_login = datetime.now()
                db.commit()
                db.refresh(lover)
            
            # 转换为字典
            return {
                "id": lover.id,
                "user_id": lover.user_id,
                "name": lover.name,
                "gender": lover.gender,
                "ai_name": lover.ai_name if lover.ai_name else "小红",
                "create_date": lover.create_date,
                "last_login": lover.last_login,
                "stats": lover.stats if lover.stats else {},
                "chat_history": lover.chat_history if lover.chat_history else [],
                "learned_content": lover.learned_content if hasattr(lover, 'learned_content') and lover.learned_content else []
            }
        else:
            # 创建新记录，初始化8大数值
            default_stats = {
                "好感度": 50,
                "心动值": 30,
                "醋坛子": 20,
                "护短值": 40,
                "黏人值": 35,
                "信任度": 25,
                "撒娇能量": 20,  # 初始值改为20
                "暗恋值": 15
            }
            
            new_lover = Lover(
                user_id=user_id,  # 关键：关联登录用户的ID
                name=name,
                gender=gender,
                ai_name=ai_name,
                create_date=datetime.now(),
                last_login=datetime.now(),
                stats=default_stats,
                chat_history=[]
            )
            db.add(new_lover)
            db.commit()
            db.refresh(new_lover)
            
            return {
                "id": new_lover.id,
                "user_id": new_lover.user_id,  # 确保返回 user_id 字段
                "name": new_lover.name,
                "gender": new_lover.gender,
                "ai_name": new_lover.ai_name if new_lover.ai_name else "小红",
                "create_date": new_lover.create_date,
                "last_login": new_lover.last_login,
                "stats": new_lover.stats,
                "chat_history": new_lover.chat_history,
                "learned_content": new_lover.learned_content if hasattr(new_lover, 'learned_content') and new_lover.learned_content else []
            }
    finally:
        db.close()


def update_lover(lover_dict: dict):
    """
    更新 lover 记录
    
    Args:
        lover_dict: 包含 id 和要更新的字段的字典
    """
    if SessionLocal is None:
        raise Exception("数据库未配置，请检查 DATABASE_URL 环境变量或 secrets.toml 配置")
    db = SessionLocal()
    try:
        lover = db.query(Lover).filter(Lover.id == lover_dict["id"]).first()
        if not lover:
            raise ValueError(f"Lover with id {lover_dict['id']} not found")
        
        # 更新字段
        if "name" in lover_dict:
            lover.name = lover_dict["name"]
        if "gender" in lover_dict:
            lover.gender = lover_dict["gender"]
        if "ai_name" in lover_dict:
            lover.ai_name = lover_dict["ai_name"]
        if "stats" in lover_dict:
            lover.stats = lover_dict["stats"]
        if "learned_content" in lover_dict:
            lover.learned_content = lover_dict["learned_content"]
        if "chat_history" in lover_dict:
            # 确保 chat_history 是列表格式
            chat_history = lover_dict["chat_history"]
            if chat_history is None:
                chat_history = []
            elif not isinstance(chat_history, list):
                # 如果不是列表，尝试转换
                if isinstance(chat_history, str):
                    try:
                        import json
                        chat_history = json.loads(chat_history)
                    except:
                        chat_history = []
                else:
                    chat_history = []
            lover.chat_history = chat_history
        if "last_login" in lover_dict:
            lover.last_login = lover_dict["last_login"]
        
        db.commit()
        db.refresh(lover)  # 刷新对象，确保数据已保存
    finally:
        db.close()


# 初始化表（导入时自动执行）
init_tables()

