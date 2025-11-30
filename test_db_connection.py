# 测试数据库连接脚本
import os
import sys

# 设置 UTF-8 编码（Windows 兼容）
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 50)
print("测试数据库连接")
print("=" * 50)
print()

# 检查依赖
print("检查依赖...")
try:
    from dotenv import load_dotenv
    print("✓ python-dotenv 已安装")
except ImportError:
    print("✗ python-dotenv 未安装")
    print("  请运行: pip install python-dotenv")
    print("  或运行: pip install -r requirements.txt")
    sys.exit(1)

try:
    from sqlalchemy import create_engine
    print("✓ SQLAlchemy 已安装")
except ImportError:
    print("✗ SQLAlchemy 未安装")
    print("  请运行: pip install sqlalchemy")
    print("  或运行: pip install -r requirements.txt")
    sys.exit(1)

try:
    import psycopg2
    print("✓ psycopg2-binary 已安装")
except ImportError:
    print("✗ psycopg2-binary 未安装")
    print("  请运行: pip install psycopg2-binary")
    print("  或运行: pip install -r requirements.txt")
    sys.exit(1)

print()

# 读取配置
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123456@localhost:5432/redbook_ai")

# 尝试从 secrets.toml 读取（如果存在）
secrets_path = ".streamlit/secrets.toml"
if os.path.exists(secrets_path):
    try:
        # Python 3.11+ 使用内置 tomllib
        try:
            import tomllib
        except ImportError:
            # Python < 3.11，尝试使用 tomli
            try:
                import tomli as tomllib
            except ImportError:
                tomllib = None
        
        if tomllib:
            with open(secrets_path, "rb") as f:
                secrets = tomllib.load(f)
                if "database" in secrets:
                    db_config = secrets["database"]
                    DATABASE_URL = f"postgresql://{db_config.get('user', 'postgres')}:{db_config.get('password', '123456')}@{db_config.get('host', 'localhost')}:{db_config.get('port', '5432')}/{db_config.get('dbname', 'redbook_ai')}"
                    print("✓ 从 secrets.toml 读取配置成功")
                    print(f"  数据库URL: postgresql://{db_config.get('user', 'postgres')}:***@{db_config.get('host', 'localhost')}:{db_config.get('port', '5432')}/{db_config.get('dbname', 'redbook_ai')}")
                else:
                    print("✓ 从 .env 读取配置")
                    print(f"  数据库URL: {DATABASE_URL.split('@')[0]}@***")
        else:
            print("⚠ 无法读取 secrets.toml（需要 Python 3.11+ 或安装 tomli），使用 .env 配置")
            print(f"  数据库URL: {DATABASE_URL.split('@')[0]}@***")
    except Exception as e:
        print(f"⚠ 读取 secrets.toml 失败: {e}，使用 .env 配置")
        print(f"  数据库URL: {DATABASE_URL.split('@')[0]}@***")
else:
    print("✓ 从 .env 读取配置")
    print(f"  数据库URL: {DATABASE_URL.split('@')[0]}@***")

print()

# 测试连接
print("正在连接数据库...")
try:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    with engine.connect() as conn:
        print("✓ 数据库连接成功！")
        
        # SQLAlchemy 2.0 需要使用 text()
        from sqlalchemy import text
        
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print(f"  PostgreSQL 版本: {version.split(',')[0]}")
        
        # 检查数据库是否存在
        result = conn.execute(text("SELECT 1 FROM pg_database WHERE datname = 'redbook_ai';"))
        if result.fetchone():
            print("✓ 数据库 'redbook_ai' 存在")
        else:
            print("✗ 数据库 'redbook_ai' 不存在")
            print("  请运行: CREATE DATABASE redbook_ai;")
except Exception as e:
    print(f"✗ 数据库连接失败: {e}")
    print()
    print("可能的原因：")
    print("1. PostgreSQL 服务未启动")
    print("   Windows: 打开'服务'管理器，查找 'postgresql' 服务")
    print("   或运行: Get-Service postgresql*")
    print()
    print("2. 数据库 'redbook_ai' 不存在")
    print("   运行: psql -U postgres")
    print("   然后: CREATE DATABASE redbook_ai;")
    print()
    print("3. 用户名或密码错误")
    print("   检查 .streamlit/secrets.toml 或 .env 中的配置")
    print()
    print("4. 端口号不正确（默认 5432）")
    print("   检查 .streamlit/secrets.toml 或 .env 中的端口配置")

print()
print("=" * 50)
