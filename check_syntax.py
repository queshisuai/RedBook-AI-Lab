# 检查 pages/4_Evaluator.py 的语法
import ast
import sys

try:
    with open('pages/4_Evaluator.py', 'r', encoding='utf-8') as f:
        code = f.read()
    
    # 尝试解析语法
    ast.parse(code)
    print("✓ 语法检查通过！没有发现语法错误。")
    sys.exit(0)
except SyntaxError as e:
    print(f"✗ 语法错误:")
    print(f"  文件: {e.filename}")
    print(f"  行号: {e.lineno}")
    print(f"  位置: {e.offset}")
    print(f"  错误: {e.msg}")
    print(f"  文本: {e.text}")
    sys.exit(1)
except Exception as e:
    print(f"✗ 检查失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

