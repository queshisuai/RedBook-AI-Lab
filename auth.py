# auth.py
import streamlit as st
try:
    from db.models import SessionLocal, User
    DB_AVAILABLE = True
except Exception as e:
    DB_AVAILABLE = False
    SessionLocal = None
    User = None
    print(f"警告: 数据库模型导入失败: {e}")

try:
    import bcrypt as bcrypt_lib  # type: ignore
    USE_DIRECT_BCRYPT = True
except ImportError:
    try:
        from passlib.hash import bcrypt as bcrypt_lib  # type: ignore
        USE_DIRECT_BCRYPT = False
    except ImportError:
        bcrypt_lib = None
        USE_DIRECT_BCRYPT = None
        print("警告: bcrypt 和 passlib 都未安装，密码功能将不可用")


def get_current_user():
    return st.session_state.get("user")


def truncate_password_to_72_bytes(password: str) -> str:
    """
    将密码截断到72字节以内，确保不会截断多字节字符
    
    Args:
        password: 原始密码字符串
        
    Returns:
        截断后的密码字符串（确保不超过72字节）
    """
    password_bytes = password.encode('utf-8')
    
    # 如果已经小于等于72字节，直接返回
    if len(password_bytes) <= 72:
        return password
    
    # 截断到72字节
    password_bytes = password_bytes[:72]
    
    # 尝试解码，如果失败则继续截断直到可以解码
    while len(password_bytes) > 0:
        try:
            return password_bytes.decode('utf-8')
        except UnicodeDecodeError:
            password_bytes = password_bytes[:-1]
    
    # 如果全部截断都无法解码，返回空字符串（这种情况不应该发生）
    return ""


def login(username: str, password: str) -> bool:
    if not DB_AVAILABLE:
        st.error("数据库模块导入失败，请检查依赖是否已安装。运行: pip install sqlalchemy psycopg2-binary")
        return False
    if SessionLocal is None:
        st.error("""
        **数据库连接失败，无法登录。**
        
        请检查：
        1. PostgreSQL 服务是否正在运行
        2. 数据库 'redbook_ai' 是否已创建（运行: `CREATE DATABASE redbook_ai;`）
        3. `.streamlit/secrets.toml` 或 `.env` 中的配置是否正确
        4. 用户名、密码、端口号是否正确（默认端口 5432）
        
        可以运行 `python test_db_connection.py` 测试数据库连接。
        """)
        return False
    db = SessionLocal()
    try:
        # 用户名/密码为空的校验交给前端页面处理，这里只做逻辑判断
        if not username or not password:
            return False
        
        # bcrypt限制密码最长72字节，需要按字节截断
        password = truncate_password_to_72_bytes(password)
        
        user = db.query(User).filter(User.username == username).first()
        if user:
            try:
                if USE_DIRECT_BCRYPT:
                    # 直接使用bcrypt库验证
                    password_bytes = password.encode('utf-8')
                    # password_hash在数据库中存储为字符串，需要转换为bytes
                    if isinstance(user.password_hash, str):
                        hash_bytes = user.password_hash.encode('utf-8')
                    else:
                        hash_bytes = user.password_hash
                    
                    if bcrypt_lib.checkpw(password_bytes, hash_bytes):
                        st.session_state.user = {"id": user.id, "username": user.username}
                        return True
                else:
                    # 使用passlib的bcrypt验证
                    if bcrypt_lib.verify(password, user.password_hash):
                        st.session_state.user = {"id": user.id, "username": user.username}
                        return True
            except Exception as e:
                # 验证失败时不显示具体错误，只显示通用错误信息
                pass
        
        # 未找到用户或密码校验失败：只返回 False，不在这里重复弹错误提示
        return False
    finally:
        db.close()


def register(username: str, password: str) -> bool:
    if not DB_AVAILABLE:
        st.error("数据库模块导入失败，请检查依赖是否已安装。运行: pip install sqlalchemy psycopg2-binary")
        return False
    if SessionLocal is None:
        st.error("""
        **数据库连接失败，无法注册。**
        
        请检查：
        1. PostgreSQL 服务是否正在运行
        2. 数据库 'redbook_ai' 是否已创建（运行: `CREATE DATABASE redbook_ai;`）
        3. `.streamlit/secrets.toml` 或 `.env` 中的配置是否正确
        4. 用户名、密码、端口号是否正确（默认端口 5432）
        
        可以运行 `python test_db_connection.py` 测试数据库连接。
        """)
        return False
    if bcrypt_lib is None:
        st.error("密码加密库未安装，无法注册。请运行: pip install passlib[bcrypt] 或 pip install bcrypt")
        return False
    db = SessionLocal()
    try:
        # 验证用户名
        if not username or not username.strip():
            st.error("用户名不能为空")
            return False
        
        if len(username) > 50:
            st.error("用户名不能超过50个字符")
            return False
        
        # 验证密码
        if not password:
            st.error("密码不能为空")
            return False
        
        # 密码长度验证：6-32位
        if len(password) < 6:
            st.error("密码长度至少为6位")
            return False
        
        if len(password) > 32:
            st.error("密码长度不能超过32位")
            return False
        
        # 密码复杂度验证：必须包含大小写字母和数字
        has_lower = any(c.islower() for c in password)
        has_upper = any(c.isupper() for c in password)
        has_digit = any(c.isdigit() for c in password)
        
        if not has_lower:
            st.error("密码必须包含至少一个小写字母")
            return False
        
        if not has_upper:
            st.error("密码必须包含至少一个大写字母")
            return False
        
        if not has_digit:
            st.error("密码必须包含至少一个数字")
            return False
        
        # bcrypt限制密码最长72字节，如果超过需要截断（但32位字符通常不会超过72字节）
        password = truncate_password_to_72_bytes(password)
        
        # 最终验证：确保密码字节长度不超过72
        final_byte_length = len(password.encode('utf-8'))
        if final_byte_length > 72:
            st.error(f"密码处理失败（{final_byte_length}字节），请使用更短的密码")
            return False
        
        if db.query(User).filter(User.username == username).first():
            st.error("用户名已存在")
            return False
        
        # 确保密码不超过72字节后再hash
        # 再次截断以确保安全（双重保险）
        password = truncate_password_to_72_bytes(password)
        final_check = len(password.encode('utf-8'))
        if final_check > 72:
            st.error(f"密码处理失败（{final_check}字节），请使用更短的密码")
            return False
        
        try:
            # 根据可用的库选择加密方式
            if USE_DIRECT_BCRYPT:
                # 直接使用bcrypt库加密
                password_bytes = password.encode('utf-8')
                # 确保不超过72字节
                if len(password_bytes) > 72:
                    password_bytes = password_bytes[:72]
                    password = password_bytes.decode('utf-8', errors='ignore')
                
                salt = bcrypt_lib.gensalt()
                hashed = bcrypt_lib.hashpw(password_bytes, salt).decode('utf-8')
            else:
                # 使用passlib的bcrypt加密
                hashed = bcrypt_lib.hash(password)
        except ValueError as e:
            # 如果bcrypt仍然报错，说明我们的截断逻辑有问题
            error_msg = str(e)
            if "72 bytes" in error_msg.lower():
                st.error(f"密码过长（{final_check}字节），bcrypt限制为72字节。请使用更短的密码。")
            else:
                st.error(f"密码处理失败: {error_msg}")
            return False
        except Exception as e:
            st.error(f"注册失败: {str(e)}")
            return False
        
        new_user = User(username=username, password_hash=hashed)
        db.add(new_user)
        db.commit()
        st.success("注册成功！请登录")
        return True
    except Exception as e:
        st.error(f"注册失败: {str(e)}")
        return False
    finally:
        db.close()


def logout():
    st.session_state.clear()
    st.rerun()

