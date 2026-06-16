#!/usr/bin/env python3
"""
Mermaid 图表渲染工具 v2
支持 Kroki.io（主）和 Mermaid.ink（备）两种渲染后端
零本地依赖，纯 HTTP URL 拼接
"""
import base64
import json
import sys
import zlib
import urllib.request


def _kroki_encode(mermaid_code: str) -> str:
    """Kroki.io 编码: zlib compress + base64url"""
    payload = mermaid_code.encode("utf-8")
    compressed = zlib.compress(payload, level=9)
    encoded = base64.urlsafe_b64encode(compressed).decode("ascii")
    return encoded


def _mermaid_ink_encode(mermaid_code: str) -> str:
    """Mermaid.ink 编码: 纯 base64url"""
    encoded = base64.urlsafe_b64encode(mermaid_code.encode("utf-8")).decode("ascii").rstrip("=")
    return encoded


def render_mermaid(mermaid_code: str, fmt: str = "png", backend: str = "kroki") -> dict:
    """
    将 Mermaid 代码渲染为图片 URL

    Args:
        mermaid_code: Mermaid 图表代码
        fmt: 输出格式 "png" | "svg" | "jpeg"
        backend: 渲染后端 "kroki" | "mermaid_ink"

    Returns:
        {"url": str, "backend": str, "format": str}
    """
    if backend == "kroki":
        encoded = _kroki_encode(mermaid_code)
        url = f"https://kroki.io/mermaid/{fmt}/{encoded}"
    else:
        encoded = _mermaid_ink_encode(mermaid_code)
        url = f"https://mermaid.ink/img/{encoded}?type={fmt}"

    return {"url": url, "backend": backend, "format": fmt}


def check_backend_health(backend: str = "kroki", timeout: int = 5) -> bool:
    """检查渲染后端是否可达（用 GET 请求）"""
    try:
        req = urllib.request.Request(
            f"https://{backend}.io/",
            headers={"User-Agent": "Mozilla/5.0"},
            method="GET",
        )
        urllib.request.urlopen(req, timeout=timeout)
        return True
    except Exception:
        return False


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--help":
        print("Usage: python3 mermaid_render.py [diagram_name] [format] [backend]")
        print("  Reads Mermaid code from stdin, outputs JSON with image URL")
        print("  format:  png (default) | svg | jpeg")
        print("  backend: kroki (default) | mermaid_ink")
        sys.exit(0)

    name = sys.argv[1] if len(sys.argv) > 1 else "diagram"
    fmt = sys.argv[2] if len(sys.argv) > 2 else "png"
    backend = sys.argv[3] if len(sys.argv) > 3 else "mermaid_ink"

    code = sys.stdin.read()
    if not code.strip():
        print("Error: No Mermaid code provided", file=sys.stderr)
        sys.exit(1)

    # 尝试主后端，失败自动降级
    result = render_mermaid(code, fmt, backend)

    # URL 可达性检查：发送 GET 请求验证
    try:
        test_req = urllib.request.Request(
            result["url"],
            headers={"User-Agent": "Mozilla/5.0"},
            method="GET",
        )
        resp = urllib.request.urlopen(test_req, timeout=10)
        actual_backend = backend
    except Exception as e:
        actual_backend = "mermaid_ink"
        result = render_mermaid(code, fmt, "mermaid_ink")

    output = {
        "name": name,
        "format": fmt,
        "url": result["url"],
        "backend": actual_backend,
    }
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()
