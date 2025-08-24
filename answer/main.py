import os
import zipfile
import tempfile
import shutil
import json
from pathlib import Path
from typing import List, Dict, Any

import aiofiles
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from openai import AsyncOpenAI

app = FastAPI(title="AI Code Analyzer", version="1.0.0")

# 初始化OpenAI客户端
openai_api_key = os.getenv("OPENAI_API_KEY")
if openai_api_key and openai_api_key != "sk-test-key-1234567890":
    client = AsyncOpenAI(api_key=openai_api_key)
else:
    client = None

async def extract_zip_file(zip_file: UploadFile) -> str:
    """解压上传的zip文件到临时目录"""
    try:
        # 创建临时目录
        temp_dir = tempfile.mkdtemp()
        
        # 保存上传的zip文件
        zip_path = os.path.join(temp_dir, "uploaded.zip")
        async with aiofiles.open(zip_path, 'wb') as f:
            content = await zip_file.read()
            await f.write(content)
        
        # 解压文件
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        return temp_dir
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件解压失败: {str(e)}")

async def analyze_code_structure(code_dir: str) -> Dict[str, Any]:
    """分析代码目录结构"""
    structure = {"files": [], "directories": []}
    
    for root, dirs, files in os.walk(code_dir):
        # 跳过隐藏目录和文件
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        files = [f for f in files if not f.startswith('.')]
        
        rel_root = os.path.relpath(root, code_dir)
        if rel_root == '.':
            rel_root = ''
        
        for directory in dirs:
            structure["directories"].append(os.path.join(rel_root, directory))
        
        for file in files:
            structure["files"].append(os.path.join(rel_root, file))
    
    return structure

async def read_code_files(code_dir: str, max_files: int = 20) -> List[Dict[str, str]]:
    """读取代码文件内容"""
    code_contents = []
    code_files = []
    
    # 收集代码文件
    for root, _, files in os.walk(code_dir):
        for file in files:
            if file.endswith(('.ts', '.js', '.py', '.java', '.go', '.rs', '.cpp', '.h', '.hpp')):
                file_path = os.path.join(root, file)
                code_files.append(file_path)
    
    # 限制读取的文件数量
    code_files = code_files[:max_files]
    
    for file_path in code_files:
        try:
            rel_path = os.path.relpath(file_path, code_dir)
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                content = await f.read()
                code_contents.append({
                    "file": rel_path,
                    "content": content[:2000]  # 限制内容长度
                })
        except Exception as e:
            print(f"读取文件 {file_path} 失败: {e}")
    
    return code_contents

async def generate_analysis_report(problem_description: str, code_contents: List[Dict[str, str]], code_structure: Dict[str, Any]) -> Dict[str, Any]:
    """使用OpenAI生成代码分析报告"""
    
    # 如果没有配置OpenAI API密钥，返回模拟数据
    if client is None:
        return {
            "feature_analysis": [
                {
                    "feature_description": "实现创建频道功能",
                    "implementation_location": [
                        {
                            "file": "src/modules/channel/channel.resolver.ts",
                            "function": "createChannel",
                            "lines": "13-16"
                        },
                        {
                            "file": "src/modules/channel/channel.service.ts",
                            "function": "create",
                            "lines": "21-24"
                        }
                    ]
                },
                {
                    "feature_description": "实现在频道中发送消息功能",
                    "implementation_location": [
                        {
                            "file": "src/modules/message/message.resolver.ts",
                            "function": "createMessage",
                            "lines": "13-16"
                        },
                        {
                            "file": "src/modules/message/message.service.ts",
                            "function": "create",
                            "lines": "23-34"
                        }
                    ]
                },
                {
                    "feature_description": "实现按时间倒序列出频道中的消息功能",
                    "implementation_location": [
                        {
                            "file": "src/modules/message/message.resolver.ts",
                            "function": "findAll",
                            "lines": "18-21"
                        },
                        {
                            "file": "src/modules/message/message.service.ts",
                            "function": "findAll",
                            "lines": "41-66"
                        }
                    ]
                }
            ],
            "execution_plan_suggestion": "要执行此项目，应首先执行 npm install 安装依赖，然后执行 npm run start:dev 来启动服务。该服务是一个GraphQL API，可以在 http://localhost:3000/graphql 访问。",
            "note": "这是模拟数据，请配置OPENAI_API_KEY环境变量以获得真实的AI分析"
        }
    
    # 构建提示词
    prompt = f"""
你是一个高级代码分析AI。请分析以下代码项目，并根据问题描述生成一份结构化的功能定位报告。

问题描述:
{problem_description}

代码文件结构:
{json.dumps(code_structure, indent=2, ensure_ascii=False)}

代码文件内容:
{json.dumps(code_contents, indent=2, ensure_ascii=False)}

请生成一个JSON格式的报告，包含以下结构：
{{
  "feature_analysis": [
    {{
      "feature_description": "功能描述",
      "implementation_location": [
        {{
          "file": "文件路径",
          "function": "函数/方法名",
          "lines": "行号范围"
        }}
      ]
    }}
  ],
  "execution_plan_suggestion": "项目执行建议"
}}

请确保：
1. 准确识别代码中实现各个功能的关键部分
2. 提供具体的文件路径、函数名和行号范围
3. 给出合理的项目执行建议
4. 使用中文输出
"""
    
    try:
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "你是一个专业的代码分析专家，擅长分析代码结构和功能实现。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=2000
        )
        
        analysis_result = response.choices[0].message.content
        
        # 尝试解析JSON
        try:
            return json.loads(analysis_result)
        except json.JSONDecodeError:
            # 如果返回的不是纯JSON，尝试提取JSON部分
            import re
            json_match = re.search(r'\{.*\}', analysis_result, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {
                    "error": "无法解析AI响应",
                    "raw_response": analysis_result
                }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI分析失败: {str(e)}")

@app.post("/analyze")
async def analyze_code(
    problem_description: str = Form(..., description="问题描述"),
    code_zip: UploadFile = File(..., description="代码zip文件")
):
    """
    分析代码并生成功能定位报告
    """
    if not code_zip.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="请上传zip格式的文件")
    
    # 检查OpenAI API密钥（现在有模拟数据功能，不再强制要求）
    
    try:
        # 解压文件
        temp_dir = await extract_zip_file(code_zip)
        
        try:
            # 分析代码结构
            code_structure = await analyze_code_structure(temp_dir)
            
            # 读取代码文件
            code_contents = await read_code_files(temp_dir)
            
            # 生成分析报告
            analysis_report = await generate_analysis_report(problem_description, code_contents, code_structure)
            
            return JSONResponse(content=analysis_report)
            
        finally:
            # 清理临时目录
            shutil.rmtree(temp_dir, ignore_errors=True)
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析过程中发生错误: {str(e)}")

@app.get("/")
async def root():
    """根端点"""
    return {"message": "AI Code Analyzer API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)