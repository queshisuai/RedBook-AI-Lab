"""
风格仿写数据存储工具函数
"""
from db.models import SessionLocal, StyleMimic
from sqlalchemy import text
import json


def save_style_mimic(user_id: int, reference_note: str, style_features: str, 
                     generated_content: str, product: str = None, 
                     template: str = None, model: str = None) -> StyleMimic:
    """
    保存风格仿写记录
    
    Args:
        user_id: 用户ID
        reference_note: 参考笔记内容
        style_features: 提取的风格特征
        generated_content: 生成的内容
        product: 商品/主题
        template: 使用的模板
        model: 使用的模型
        
    Returns:
        StyleMimic对象
    """
    db = SessionLocal()
    try:
        style_mimic = StyleMimic(
            user_id=user_id,
            reference_note=reference_note,
            style_features=style_features,
            generated_content=generated_content,
            product=product,
            template=template,
            model=model
        )
        db.add(style_mimic)
        db.commit()
        db.refresh(style_mimic)
        return style_mimic
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def get_user_style_mimics(user_id: int, limit: int = 50):
    """
    获取用户的风格仿写记录
    
    Args:
        user_id: 用户ID
        limit: 返回的最大记录数
        
    Returns:
        风格仿写记录列表
    """
    db = SessionLocal()
    try:
        return db.query(StyleMimic).filter(
            StyleMimic.user_id == user_id
        ).order_by(StyleMimic.created_at.desc()).limit(limit).all()
    finally:
        db.close()


def delete_style_mimic(mimic_id: int, user_id: int) -> bool:
    """
    删除指定的风格仿写记录
    
    Args:
        mimic_id: 记录ID
        user_id: 用户ID（用于验证权限）
        
    Returns:
        是否删除成功
    """
    db = SessionLocal()
    try:
        mimic = db.query(StyleMimic).filter(
            StyleMimic.id == mimic_id,
            StyleMimic.user_id == user_id
        ).first()
        if mimic:
            db.delete(mimic)
            db.commit()
            return True
        return False
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def clear_user_style_mimics(user_id: int) -> int:
    """
    清空用户的所有风格仿写记录
    
    Args:
        user_id: 用户ID
        
    Returns:
        删除的记录数
    """
    db = SessionLocal()
    try:
        count = db.query(StyleMimic).filter(
            StyleMimic.user_id == user_id
        ).delete()
        db.commit()
        return count
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def init_style_mimic_table():
    """初始化风格仿写表（如果不存在则创建）"""
    from db.models import engine, Base
    if engine is not None:
        Base.metadata.create_all(engine)

