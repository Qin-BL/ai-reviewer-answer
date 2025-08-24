#!/usr/bin/env python3
"""
简单测试脚本 - 验证分析端点功能
"""

import requests
import json

def test_analyze_endpoint():
    """测试分析端点"""
    print("测试分析端点...")
    
    # 创建一个简单的测试zip文件（包含一个示例文件）
    import zipfile
    import tempfile
    import os
    
    # 创建临时zip文件
    with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as tmp_zip:
        with zipfile.ZipFile(tmp_zip.name, 'w') as zipf:
            # 添加一个简单的测试文件
            zipf.writestr('test.txt', 'This is a test file')
            zipf.writestr('src/main.py', 'def hello():\n    return "Hello World"')
        
        # 准备请求
        with open(tmp_zip.name, 'rb') as f:
            files = {
                'code_zip': ('test.zip', f, 'application/zip')
            }
            
            data = {
                'problem_description': '测试代码分析功能'
            }
            
            try:
                response = requests.post(
                    'http://localhost:8000/analyze',
                    files=files,
                    data=data
                )
                
                print(f"状态码: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    print("✅ 分析端点请求成功")
                    print(f"响应内容: {json.dumps(result, indent=2, ensure_ascii=False)}")
                    
                    # 验证响应结构
                    if 'feature_analysis' in result:
                        print("✅ 响应包含feature_analysis字段")
                        return True
                    else:
                        print("❌ 响应缺少feature_analysis字段")
                        return False
                else:
                    print(f"❌ 请求失败: {response.text}")
                    return False
                    
            except Exception as e:
                print(f"❌ 请求异常: {e}")
                return False
            finally:
                # 清理临时文件（确保文件已关闭）
                try:
                    os.unlink(tmp_zip.name)
                except PermissionError:
                    pass  # 如果文件仍在被使用，忽略错误

def main():
    """主测试函数"""
    print("=" * 50)
    print("简单API测试")
    print("=" * 50)
    
    if test_analyze_endpoint():
        print("\n🎉 测试通过!")
        return 0
    else:
        print("\n❌ 测试失败")
        return 1

if __name__ == "__main__":
    exit(main())