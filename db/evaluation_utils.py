"""
智能评分数据存储工具函数
"""
from db.models import SessionLocal, Evaluation
from sqlalchemy import text
import json


def save_evaluation(user_id: int, product: str = None, note_a: str = None, 
                   note_b: str = None, score_a: dict = None, score_b: dict = None,
                   template_a: str = None, template_b: str = None,
                   style_option_a: str = None, style_option_b: str = None,
                   style_features_a: str = None, style_features_b: str = None,
                   model: str = None) -> Evaluation:
    """
    保存智能评分记录（AB测试）
    
    Args:
        user_id: 用户ID
        product: 商品/主题
        note_a: A版笔记内容
        note_b: B版笔记内容
        score_a: A版评分结果（字典）
        score_b: B版评分结果（字典）
        template_a: A版模板
        template_b: B版模板
        style_option_a: A版风格选项
        style_option_b: B版风格选项
        style_features_a: A版风格特征
        style_features_b: B版风格特征
        model: 使用的模型
        
    Returns:
        Evaluation对象
    """
    db = SessionLocal()
    try:
        evaluation = Evaluation(
            user_id=user_id,
            product=product,
            note_a=note_a,
            note_b=note_b,
            score_a=score_a,
            score_b=score_b,
            template_a=template_a,
            template_b=template_b,
            style_option_a=style_option_a,
            style_option_b=style_option_b,
            style_features_a=style_features_a,
            style_features_b=style_features_b,
            model=model
        )
        db.add(evaluation)
        db.commit()
        db.refresh(evaluation)
        return evaluation
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def get_user_evaluations(user_id: int, limit: int = 50):
    """
    获取用户的智能评分记录
    
    Args:
        user_id: 用户ID
        limit: 返回的最大记录数
        
    Returns:
        智能评分记录列表
    """
    db = SessionLocal()
    try:
        return db.query(Evaluation).filter(
            Evaluation.user_id == user_id
        ).order_by(Evaluation.created_at.desc()).limit(limit).all()
    finally:
        db.close()


def delete_evaluation(eval_id: int, user_id: int) -> bool:
    """
    删除指定的智能评分记录
    
    Args:
        eval_id: 记录ID
        user_id: 用户ID（用于验证权限）
        
    Returns:
        是否删除成功
    """
    db = SessionLocal()
    try:
        evaluation = db.query(Evaluation).filter(
            Evaluation.id == eval_id,
            Evaluation.user_id == user_id
        ).first()
        if evaluation:
            db.delete(evaluation)
            db.commit()
            return True
        return False
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def clear_user_evaluations(user_id: int) -> int:
    """
    清空用户的所有智能评分记录
    
    Args:
        user_id: 用户ID
        
    Returns:
        删除的记录数
    """
    db = SessionLocal()
    try:
        count = db.query(Evaluation).filter(
            Evaluation.user_id == user_id
        ).delete()
        db.commit()
        return count
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def init_evaluation_table():
    """初始化智能评分表（如果不存在则创建）"""
    from db.models import engine, Base
    if engine is not None:
        Base.metadata.create_all(engine)

