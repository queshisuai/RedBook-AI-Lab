# db/models.py
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Float, JSON
from sqlalchemy.orm import sessionmaker, relationship, declarative_base
from sqlalchemy.sql import func
from dotenv import load_dotenv
import os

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
        load_dotenv()
        DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123456@localhost:5432/redbook_ai")
except:
    # 非 Streamlit 环境，使用环境变量
    load_dotenv()
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123456@localhost:5432/redbook_ai")

try:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)  # pool_pre_ping 用于自动重连
    # 测试连接
    from sqlalchemy import text
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    SessionLocal = sessionmaker(bind=engine)
    print(f"✓ 数据库连接成功: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else '已配置'}")
except Exception as e:
    # 如果数据库连接失败，创建一个占位引擎（延迟连接）
    engine = None
    SessionLocal = None
    error_msg = str(e)
    print(f"✗ 数据库连接失败: {error_msg}")
    print(f"  数据库URL: {DATABASE_URL.split('@')[0] if '@' in DATABASE_URL else DATABASE_URL}@***")
    print("  可能的原因：")
    print("  1. PostgreSQL 服务未启动")
    print("  2. 数据库 'redbook_ai' 不存在")
    print("  3. 用户名或密码错误")
    print("  4. 端口号不正确（默认 5432）")

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    
    chats = relationship("ChatMessage", back_populates="user")
    notes = relationship("Note", back_populates="user")
    companion = relationship("Companion", uselist=False, back_populates="user")
    style_mimics = relationship("StyleMimic", back_populates="user")
    evaluations = relationship("Evaluation", back_populates="user")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    mode = Column(String(20))  # "general" or "redbook"
    role = Column(String(20))      # user / assistant / system
    content = Column(Text)
    model = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())
    
    user = relationship("User", back_populates="chats")


class Note(Base):
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(Text)
    content = Column(Text)
    product = Column(String(200))
    created_at = Column(DateTime, server_default=func.now())
    
    user = relationship("User", back_populates="notes")


class Companion(Base):
    __tablename__ = "companions"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    name = Column(String(50), default="小红")
    mood = Column(Float, default=75.0)           # 0-100
    memory = Column(JSON, default=lambda: [])   # [{"role":..., "content":...}]
    personality = Column(Text, default="温柔治愈系妹妹，爱撒娇，会记仇")
    
    user = relationship("User", back_populates="companion")


class StyleMimic(Base):
    """风格仿写记录"""
    __tablename__ = "style_mimics"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    # 参考笔记（用于提取风格）
    reference_note = Column(Text, nullable=False)
    # 提取的风格特征
    style_features = Column(Text)
    # 生成的内容
    generated_content = Column(Text, nullable=False)
    # 商品/主题
    product = Column(String(200))
    # 使用的模板
    template = Column(String(100))
    # 使用的模型
    model = Column(String(100))
    # 创建时间
    created_at = Column(DateTime, server_default=func.now())
    
    user = relationship("User", back_populates="style_mimics")


class Evaluation(Base):
    """智能评分记录（AB测试）"""
    __tablename__ = "evaluations"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    # 商品/主题
    product = Column(String(200))
    # A版笔记内容
    note_a = Column(Text)
    # B版笔记内容
    note_b = Column(Text)
    # A版评分结果（JSON格式）
    score_a = Column(JSON)
    # B版评分结果（JSON格式）
    score_b = Column(JSON)
    # A版模板
    template_a = Column(String(100))
    # B版模板
    template_b = Column(String(100))
    # A版风格选项
    style_option_a = Column(String(50))
    # B版风格选项
    style_option_b = Column(String(50))
    # A版风格特征
    style_features_a = Column(Text)
    # B版风格特征
    style_features_b = Column(Text)
    # 使用的模型
    model = Column(String(100))
    # 创建时间
    created_at = Column(DateTime, server_default=func.now())
    
    user = relationship("User", back_populates="evaluations")


# 第一次运行自动建表（如果引擎可用）
if engine is not None:
    try:
        Base.metadata.create_all(engine)
        print("✓ 数据库表检查完成")
    except Exception as e:
        print(f"警告: 创建数据库表失败: {e}")

