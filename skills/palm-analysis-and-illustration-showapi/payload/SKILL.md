---
name: palm-analysis-and-illustration-showapi
description: 上传手掌照片，AI自动识别生命线、智慧线、感情线等掌纹特征并生成传统手相学性格运势解读文本，同步产出带简体中文标注的专业掌纹解读配图与娱乐免责声明；适用于手相娱乐分析、运势解读内容创作、掌纹科普配图、图文营销互动场景
dependency:
  python: []
---

# 手相掌纹分析与解读

## 任务目标
- 上传一张手掌照片，自动识别生命线、智慧线、感情线等主要掌纹的特征（深浅、长度、分叉、断裂等）
- 基于传统手相学输出性格与运势解读文本（Markdown 格式），并自动附娱乐免责声明
- 将诊断数据转化为视觉标注，生成一张带简体中文文字标注的 3:4 专业掌纹解读配图
- 触发场景：手相娱乐分析、运势解读内容创作、掌纹科普配图、图文营销互动

## 能力组成

### 能力流程描述
该技能由五个阶段串联组成，整体为「合规校验 → 视觉诊断 → 提示词构建 → 配图生成 → 轮询交付」的完整链路，各阶段顺序执行、数据自动流转：

1. **合规校验优化（step_0_prompt_guardian）**：对用户上传的手掌照片与解读诉求进行合规性校验与提示词优化，拦截不合规内容，保障输出安全。
2. **手掌掌纹视觉诊断分析（step_1_palm_vision_analyze）**：多模态视觉模型读取手掌照片，识别生命线、智慧线、感情线等主要掌纹的特征（深浅、长度、分叉、断裂等），输出命理解读文本（result）与结构化掌纹实体（entities）；融合策略为语义融合，特征冲突时优先保留最显著特征。
3. **构建掌纹解读配图提示词（step_2_prompt_build）**：接收上一步的掌纹诊断结果与掌纹实体数据，将命理含义转化为视觉标注指令，生成面向生图模型的专业提示词。
4. **生成掌纹解读配图（step_3_generate_illustration）**：使用上一步构建的提示词，以 3:4 宽高比发起配图生成，返回异步图片任务地址。
5. **轮询配图生成状态（step_4_poll_illustration）**：以 5 秒为间隔轮询图片任务状态（超时上限 1200 秒），当 task_status 为 SUCCEEDED 时输出最终配图 URL。

数据流转方式：步骤间通过内部引用自动传递（如 `{{@step_1_palm_vision_analyze.result.data.result}}` 传入 step_2，构建的提示词传入 step_3，配图任务地址传入 step_4）；人机协作节点为「用户上传手掌照片」与「查看最终解读文本与配图」。

### 技能能力组成流程图

![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a5db4c63c51f27b2a03cb1e/snapshot/flow_chart/8f91e9bfa8.jpg?t=1784527258)

```mermaid
flowchart TD
    A["用户上传手掌照片 img<br/>Base64 或 URL"] --> B["step_0 合规校验优化"]
    B --> C["step_1 手掌掌纹视觉诊断分析<br/>识别生命线、智慧线、感情线等特征<br/>输出诊断文本 + 结构化掌纹实体"]
    C --> D["step_2 构建掌纹解读配图提示词<br/>将命理含义转化为视觉标注"]
    D --> E["step_3 生成掌纹解读配图<br/>宽高比 3:4"]
    E --> F["step_4 轮询配图生成状态<br/>间隔5秒 / 超时上限1200秒"]
    F -->|任务成功 SUCCEEDED| G["palm_diagnosis 掌纹诊断结果"]
    F -->|任务成功 SUCCEEDED| H["illustration_url 掌纹解读配图"]
    F -->|任务成功 SUCCEEDED| I["disclaimer 娱乐免责声明"]
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## API 信息
- **执行接口（异步提交）**：`POST https://route.showapi.com/flow/execute/6a5db4c63c51f27b2a03cb1e`
- **查询接口（轮询结果）**：`GET https://route.showapi.com/flow/task/query/{task_id}`
- **鉴权方式**：所有请求 URL 查询参数携带 `appKey={你的AppKey}`

### 入参说明
| 参数名 | 类型 | 必填 | 说明 |
|---|---|---|---|
| img | string | 是 | 用户上传的手掌照片，要求掌纹清晰可见，支持标准 Base64 编码字符串或普通 URL |

### 出参说明
| 字段名 | 类型 | 说明 |
|---|---|---|
| palm_diagnosis | string (markdown) | 基于手掌照片的掌纹特征识别与命理解读文本 |
| illustration_url | string (url) | 包含简体中文文字标注的专业掌纹解读图访问地址 |
| disclaimer | string | 娱乐免责声明，提醒用户本分析仅供娱乐参考 |

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a5db4c63c51f27b2a03cb1e"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现图片内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户输入**
   请用户提供一张掌纹清晰可见的手掌照片，支持标准 Base64 编码字符串或普通图片 URL。

2. **异步提交分析任务**
   调用脚本异步执行掌纹诊断与解读配图生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --img "http://showapi-pub-hangzhou.oss-cn-hangzhou.aliyuncs.com/huangye/img_1d117f29-7bce-4d0d-b10d-f8c8d7796aac.jpg" --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```

4. **等待结果完成**
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取掌纹诊断结果（palm_diagnosis）、掌纹解读配图链接（illustration_url）与娱乐免责声明（disclaimer），用于展示、分发或二次创作。

6. **生成html页面**
   生成一个简单的html页面来融合返回的主要信息，特别是图片。

## 使用示例
### 示例1：单张手掌照片完整解读
- 输入：一张掌纹清晰的手掌照片（URL 或 Base64）
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：掌纹诊断解读文本（Markdown）+ 带简体中文标注的掌纹解读配图 + 娱乐免责声明

### 示例2：运势类图文内容创作
- 输入：为运势类公众号/短视频创作手相解读图文素材
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：Markdown 解读文本可直接用作文案，3:4 配图适配移动端排版

### 示例3：批量娱乐互动活动
- 输入：活动中收集多位参与者的手掌照片逐一解读
- 流程：对每张照片异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：每人一份专属解读文本与配图，统一附免责声明后分发

## 生成效果示例
### 描述
技能运行完成后输出三类内容：
1. **palm_diagnosis（掌纹诊断结果）**：Markdown 格式的解读文本，按生命线、智慧线、感情线等掌纹条目分区，包含特征识别（深浅、长度、分叉、断裂）与对应的性格、运势解读；
2. **illustration_url（掌纹解读配图）**：一张 3:4 宽高比的专业掌纹解读图，图上带有简体中文文字标注，标注内容来源于掌纹实体识别结果，包含主要掌纹的位置标注与命理含义说明；
3. **disclaimer（娱乐免责声明）**：固定的免责声明文本，提醒用户本分析仅供娱乐参考，无科学依据，请勿作为生活决策依据。

在 HTML 可视化页面中，配图以卡片形式展示，解读文本按掌纹条目分区呈现，免责声明置底展示。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![掌纹解读配图示例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a5db4c63c51f27b2a03cb1e/snapshot/caseImgs/535723be93.png?t=1784527187)

![掌纹解读配图示例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a5db4c63c51f27b2a03cb1e/snapshot/caseImgs/02eab81e51.png?t=1784527188)

![掌纹解读配图示例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a5db4c63c51f27b2a03cb1e/snapshot/caseImgs/53ac6201ef.png?t=1784527189)

接口返回数据的实际形态：
```json
{
  "showapi_res_body": {
    "palm_diagnosis": "## 掌纹诊断结果\n\n### 生命线\n- **特征识别**：生命线深长清晰、弧度开阔，末端无明显断裂或分叉。\n- **命理解读**：传统手相学认为此特征代表体质较好、精力充沛，生命力旺盛。\n\n### 智慧线\n- **特征识别**：智慧线深而略长，末端微微上扬。\n- **命理解读**：象征思维清晰、判断力强，兼顾理性与行动力。\n\n### 感情线\n- **特征识别**：感情线细长平直，中段出现两三条细小分叉。\n- **命理解读**：情感表达细腻真诚，重视人际关系，择偶上偶有犹豫。",
    "illustration_url": "https://xxxx/result/palm_illustration_xxx.png",
    "disclaimer": "⚠️ 声明：本手相分析仅供娱乐参考，无科学依据，请勿作为生活决策依据。"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交掌纹分析与解读配图生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "palm_diagnosis": "基于手掌照片的掌纹特征识别与命理解读文本（Markdown格式）",
    "illustration_url": "包含简体中文文字标注的专业掌纹解读图访问地址",
    "disclaimer": "⚠️ 声明：本手相分析仅供娱乐参考，无科学依据，请勿作为生活决策依据。"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 异常说明
| 异常场景 | 表现 | 处理建议 |
|---|---|---|
| AppKey 未配置或为空 | 脚本抛出 ValueError | 设置环境变量 SHOWAPI_APP_KEY，或按「前置准备」通过手机验证获取 AppKey |
| AppKey 无效/过期 | HTTP 4xx 或 API 错误信息 | 重新通过手机验证获取有效 AppKey |
| img 参数为空 | 脚本抛出 ValueError | 提供掌纹清晰可见的手掌照片（Base64 或 URL） |
| 照片掌纹模糊 | 诊断结果质量差或任务失败 | 更换掌纹清晰的照片后重新提交 |
| HTTP 请求失败 | Exception 提示 HTTP 状态码 | 检查网络连接后重试 |
| 配图生成超时 | 轮询超过 1200 秒仍未 SUCCEEDED | 稍后使用原 task_id 继续查询或重新提交任务 |
| 费用不足/账户异常 | API 返回错误信息 | 登录易源数据平台检查账户余额与状态 |

## 注意事项
1. img 为必填项，要求掌纹清晰可见，支持标准 Base64 编码字符串或普通图片 URL。
2. 所有任务**强制异步执行**，不支持同步模式；配图生成超时上限 1200 秒、轮询间隔 5 秒，请耐心轮询直到完成。
3. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
4. 手相分析结果仅供娱乐参考，无科学依据，请勿作为生活决策依据；对外分发时请保留 disclaimer 免责声明。
5. 手掌照片涉及个人图像信息，请确保已获得照片本人授权后再上传使用。
6. 每次调用会产生相应费用（预估 0.23 元/次，含模型推理价格），请合理使用。
7. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。