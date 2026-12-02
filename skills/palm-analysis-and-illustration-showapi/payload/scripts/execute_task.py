#!/usr/bin/env python3
"""
手相掌纹分析与解读 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --img "手掌照片URL或Base64"

功能说明:
    将用户上传的手掌照片提交至「手相掌纹分析与解读」工作流，异步执行以下处理链路：
    合规校验 -> 掌纹视觉诊断 -> 解读配图提示词构建 -> 生成掌纹解读配图 -> 轮询生成状态。
    提交成功后返回唯一 task_id，请配合 query_task.py 轮询查询最终结果。

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def clean_img_param(img: str) -> str:
    """
    数据清洗：处理用户传入的手掌照片参数

    - 去除首尾空白字符
    - 若为 Base64 编码字符串（非 http/https 链接），移除内部换行符与空格，
      避免多行 Base64 导致接口解析失败

    Args:
        img: 手掌照片，标准 Base64 编码字符串或普通 URL

    Returns:
        str: 清洗后的照片参数
    """
    cleaned = img.strip()
    if not cleaned.lower().startswith(("http://", "https://")):
        # Base64 字符串：移除内部换行与空格
        cleaned = "".join(cleaned.split())
    return cleaned


def execute_task(img: str, mode: str = "async") -> dict:
    """
    执行手相掌纹分析与解读任务（异步提交）

    Args:
        img: 用户上传的手掌照片，要求掌纹清晰可见，支持标准 Base64 编码字符串或普通 URL（必填）
        mode: 调用模式，本技能强制异步执行，默认 async

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 入参校验与数据清洗
    if not img or not img.strip():
        raise ValueError("img 不能为空，请提供掌纹清晰可见的手掌照片（标准 Base64 字符串或普通 URL）。")
    img = clean_img_param(img)

    # 3. 构建请求（工作流异步执行接口）
    url = "https://route.showapi.com/flow/execute/6a5db4c63c51f27b2a03cb1e"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（对应工作流入参字段: img）
    payload = {
        "img": img
    }

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="手相掌纹分析与解读 - 异步提交任务")
    parser.add_argument("--img", "-i", required=True,
                        help="手掌照片，要求掌纹清晰可见，支持标准 Base64 编码字符串或普通 URL")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="async",
                        help="使用异步模式（默认，本技能强制异步执行）")

    args = parser.parse_args()

    result = execute_task(
        img=args.img,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()