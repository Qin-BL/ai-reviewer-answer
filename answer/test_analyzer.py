#!/usr/bin/env python3
"""
测试脚本 - 验证AI代码分析器功能
"""

import requests
import json
import os

def test_health_check():
    """测试健康检查端点"""
    print("测试健康检查端点...")
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✅ 健康检查通过")
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False

def test_root_endpoint():
    """测试根端点"""
    print("测试根端点...")
    try:
        response = requests.get("http://localhost:8000/")
        if response.status_code == 200:
            data = response.json()
            if data.get("message") == "AI Code Analyzer API":
                print("✅ 根端点通过")
                return True
            else:
                print(f"❌ 根端点响应异常: {data}")
                return False
        else:
            print(f"❌ 根端点失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 根端点异常: {e}")
        return False

def test_analyze_endpoint():
    """测试分析端点（需要服务运行和OpenAI API密钥）"""
    print("测试分析端点...")
    
    # 检查示例文件是否存在
    example_zip = "../example1/nestjs-channel-messenger-demo-main.zip"
    if not os.path.exists(example_zip):
        print("⚠️  示例文件不存在，跳过分析测试")
        return True
    
    try:
        with open(example_zip, 'rb') as f:
            files = {
                'code_zip': ('test.zip', f, 'application/zip')
            }
            
            data = {
                'problem_description': '创建一个多频道论坛API，包含频道创建、消息发送和消息列表功能'
            }
            
            response = requests.post(
                "http://localhost:8000/analyze",
                files=files,
                data=data
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ 分析端点请求成功")
                print(f"响应结构: {json.dumps(result, indent=2, ensure_ascii=False)}")
                
                # 验证响应结构
                if 'feature_analysis' in result:
                    print("✅ 响应包含feature_analysis字段")
                    return True
                else:
                    print("❌ 响应缺少feature_analysis字段")
                    return False
                    
            elif response.status_code == 500 and "OpenAI API密钥" in response.text:
                print("⚠️  OpenAI API密钥未配置，跳过详细测试")
                return True
            else:
                print(f"❌ 分析端点失败: {response.status_code} - {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ 分析端点异常: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("AI代码分析器测试")
    print("=" * 50)
    
    tests = [
        test_health_check,
        test_root_endpoint,
        test_analyze_endpoint
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过!")
        return 0
    else:
        print("❌ 部分测试失败")
        return 1

if __name__ == "__main__":
    exit(main())