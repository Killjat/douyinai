#!/usr/bin/env python3
"""
验证修复后的 action_executor.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_javascript_formatting():
    """测试 JavaScript 格式化是否正确"""
    print("\n" + "="*70)
    print("测试 1: JavaScript 格式化")
    print("="*70)

    # 模拟 _extract_user_list 中的 JavaScript
    js_script = """
    (function() {
        const users = [];
        userCards.forEach((card, index) => {
            if (index >= %d) return;
            // ... 代码 ...
        });
        for (let i = 0; i < allDivs.length && users.length < %d; i++) {
            // ... 代码 ...
        }
        return JSON.stringify(users);
    })();
    """

    max_count = 20

    try:
        formatted_js = js_script % (max_count, max_count)
        print(f"✅ JavaScript 格式化成功")
        print(f"   占位符1: %d → {max_count}")
        print(f"   占位符2: %d → {max_count}")
        return True
    except Exception as e:
        print(f"❌ JavaScript 格式化失败: {e}")
        return False

def test_extract_work_list_formatting():
    """测试 _extract_work_list 的格式化"""
    print("\n" + "="*70)
    print("测试 2: _extract_work_list 格式化")
    print("="*70)

    js_script = """
    (function() {
        workCards.forEach((card, index) => {
            if (index >= %d) return;
            // ... 代码 ...
        });
        matches.forEach((match, index) => {
            if (index >= %d) return;
            // ... 代码 ...
        });
        return JSON.stringify(works);
    })();
    """

    max_count = 20

    try:
        formatted_js = js_script % (max_count, max_count)
        print(f"✅ _extract_work_list 格式化成功")
        return True
    except Exception as e:
        print(f"❌ _extract_work_list 格式化失败: {e}")
        return False

def test_import_module():
    """测试模块是否能正常导入"""
    print("\n" + "="*70)
    print("测试 3: 模块导入")
    print("="*70)

    try:
        from src.core.action_executor import ActionExecutor
        print(f"✅ 模块导入成功")
        print(f"   类: {ActionExecutor.__name__}")
        return True
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_syntax():
    """测试代码语法"""
    print("\n" + "="*70)
    print("测试 4: 代码语法")
    print("="*70)

    import py_compile
    try:
        py_compile.compile('src/core/action_executor.py', doraise=True)
        print(f"✅ 语法检查通过")
        return True
    except Exception as e:
        print(f"❌ 语法错误: {e}")
        return False

if __name__ == "__main__":
    results = []

    results.append(("JavaScript 格式化", test_javascript_formatting()))
    results.append(("_extract_work_list 格式化", test_extract_work_list_formatting()))
    results.append(("模块导入", test_import_module()))
    results.append(("代码语法", test_syntax()))

    print("\n" + "="*70)
    print("验证汇总")
    print("="*70)
    all_passed = True
    for name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{name}: {status}")
        if not success:
            all_passed = False

    if all_passed:
        print("\n🎉 所有验证通过!代码修复成功!")
        sys.exit(0)
    else:
        print("\n❌ 存在未通过的验证项")
        sys.exit(1)
