# AI Code Analyzer

一个基于FastAPI和OpenAI的代码分析AI Agent，能够分析代码仓库并生成结构化的功能定位报告。

## 功能特性

- ✅ 接收multipart/form-data请求
- ✅ 分析zip格式的代码仓库
- ✅ 使用OpenAI GPT模型进行代码分析
- ✅ 生成结构化的JSON分析报告
- ✅ Docker容器化部署
- ✅ 健康检查端点

## 快速开始

### 环境要求

- Python 3.11+
- Docker (可选)
- OpenAI API密钥

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置环境变量

复制环境变量模板文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，添加你的OpenAI API密钥：

```env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 运行服务

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

服务将在 http://localhost:8000 启动

### 使用Docker运行

1. 构建Docker镜像：
```bash
docker build -t ai-code-analyzer .
```

2. 运行容器：
```bash
docker run -p 8000:8000 -e OPENAI_API_KEY=your-api-key ai-code-analyzer
```

## API接口

### 分析代码

**端点**: `POST /analyze`

**请求格式**: `multipart/form-data`

**参数**:
- `problem_description` (string): 问题描述
- `code_zip` (file): 代码zip文件

**示例请求**:

```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "problem_description=创建一个多频道论坛API，包含频道创建、消息发送和消息列表功能" \
  -F "code_zip=@nestjs-channel-messenger-demo-main.zip"
```

**响应示例**:

```json
{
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
    }
  ],
  "execution_plan_suggestion": "要执行此项目，应首先执行 npm install 安装依赖，然后执行 npm run start:dev 来启动服务。"
}
```

### 健康检查

**端点**: `GET /health`

**响应**:
```json
{
  "status": "healthy"
}
```

### 根端点

**端点**: `GET /`

**响应**:
```json
{
  "message": "AI Code Analyzer API",
  "version": "1.0.0"
}
```

## 项目结构

```
answer/
├── main.py              # 主应用文件
├── requirements.txt     # Python依赖
├── Dockerfile          # Docker配置
├── .env.example        # 环境变量模板
└── README.md           # 项目说明
```

## 开发说明

### 代码分析流程

1. **文件上传和解压**: 接收zip文件并解压到临时目录
2. **结构分析**: 分析代码目录结构和文件类型
3. **内容读取**: 读取关键代码文件内容
4. **AI分析**: 使用OpenAI GPT模型分析代码功能
5. **报告生成**: 生成结构化的JSON报告
6. **清理**: 删除临时文件

### 错误处理

- 文件格式验证
- API密钥检查
- 网络异常处理
- 临时文件清理

## 测试

可以使用提供的示例文件进行测试：

```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "problem_description=创建一个多频道论坛API" \
  -F "code_zip=@../example1/nestjs-channel-messenger-demo-main.zip"
```

## 部署

### Docker部署

1. 构建镜像：
```bash
docker build -t ai-code-analyzer .
```

2. 运行容器：
```bash
docker run -d \
  -p 8000:8000 \
  -e OPENAI_API_KEY=your-api-key \
  --name ai-analyzer \
  ai-code-analyzer
```

### Kubernetes部署

参考Kubernetes部署文档进行集群部署。

## 许可证

MIT License