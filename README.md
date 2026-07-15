# AI 室内家装全景图项目

本项目的目标是用AI生成面向室内家装的360°全景图。 本项目使用 qwen-image 2512 作为底模，调用千问API，orbu下载本地大模型，也不再依赖 LoRA 训练或挂载。整体链路如下：

- 前端页面使用 `static/` 下的代码
- `FastAPI` 同时托管静态页面和 `POST /generate`
- 后端直接调用 Qwen Image 同步接口
- 生成结果会下载到本地 `storage/outputs/`，同时转成 base64 返回前端展示

## 本项目目前的问题

本项目正在进行中，目前生图模型的训练还没有做到预期效果，生图的功能不完整，所以本项目仅供参考前端和后端。

- 访问前端的方法：直接打开  `static/` 下的 `index.html` 文件即可

## 目录结构

```text
.
├── app
│   ├── api
│   ├── core
│   └── services
├── static
└── storage
    └── outputs
```

## 1. 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. 配置环境变量

```bash
cp .env.example .env
```

重点配置：

- `DASHSCOPE_API_KEY`: 你的 Qwen Image API Key
- `DASHSCOPE_BASE_URL`: 中国站用 `https://dashscope.aliyuncs.com`，国际站用 `https://dashscope-intl.aliyuncs.com`
- `QWEN_IMAGE_MODEL`:  `qwen-image-2.0`

## 3. 启动服务

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

启动后访问：

- 首页: `http://127.0.0.1:8000/`
- 健康检查: `http://127.0.0.1:8000/health`

## 4. 接口说明

### `POST /generate`

请求体示例：

```json
{
  "prompt": "现代奶油风客厅，落地窗，木质地板，适合家庭聚会",
  "negative_prompt": "模糊，低清晰度，畸变",
  "width": 1024,
  "height": 512,
  "model": "qwen-image-2.0",
  "seed": 42,
  "prompt_extend": true,
  "watermark": false
}
```

返回示例：

```json
{
  "image_base64": "<base64>",
  "image_url": "https://dashscope-result-xxx.png",
  "mime_type": "image/png",
  "saved_path": "/absolute/path/to/storage/outputs/20260402_120101_ab12cd34.png",
  "seed": 42,
  "width": 1024,
  "height": 512
}
```

## 5. 前端说明

- 页面点击“开始创作”后会直接请求 `/generate`
- 成功后生成图片会立即显示在页面中
- 同一张图也会保存到本地 `storage/outputs/`
- 页面仍然保留全景播放器，适合 2:1 的全景图预览

## 6. 注意事项

- 当前后端按官方同步接口调用 Qwen Image，并在服务端二次下载图片再回传给前端
- 图片总像素限制为 `512x512` 到 `2048x2048`
- 如果接口报鉴权错误，优先检查 API Key 和区域地址是否匹配

官方参考：

- [Qwen-Image API reference](https://www.alibabacloud.com/help/en/model-studio/qwen-image-api)
- [Model list](https://www.alibabacloud.com/help/en/model-studio/models)
