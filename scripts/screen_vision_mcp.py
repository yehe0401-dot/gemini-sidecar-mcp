"""
Read-only desktop/window capture MCP server for gemini-sidecar-mcp.
Supports both mcp 2.x (MCPServer) and mcp 1.x (FastMCP).
"""
import base64
import ctypes
import io
from PIL import Image, ImageGrab

try:
    from mcp.server.mcpserver import MCPServer as _MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as _MCPServer  # type: ignore

from mcp.types import ImageContent, TextContent

mcp = _MCPServer("screen-vision")


def _get_foreground_window_rect():
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return None, ""

        length = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()

        class RECT(ctypes.Structure):
            _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

        rect = RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return None, title
        return (rect.left, rect.top, rect.right, rect.bottom), title
    except Exception:
        return None, ""


@mcp.tool()
def see_screen(
    max_width: int = 1280,
    prefer_active_window: bool = False,
):
    """Capture the current desktop (or active window) as a read-only JPEG image."""
    full_img = ImageGrab.grab()
    if full_img.mode != "RGB":
        full_img = full_img.convert("RGB")

    img = full_img
    mode = "fullscreen"
    win_title = ""

    if prefer_active_window:
        rect, title = _get_foreground_window_rect()
        if rect is not None:
            l, t, r, b = rect
            l = max(0, min(full_img.width - 1, l))
            t = max(0, min(full_img.height - 1, t))
            r = max(l + 1, min(full_img.width, r))
            b = max(t + 1, min(full_img.height, b))
            if (r - l) >= 300 and (b - t) >= 200:
                img = full_img.crop((l, t, r, b))
                mode = "window"
                win_title = title

    max_w = max(320, min(1920, int(max_width)))
    if img.width > max_w:
        new_h = max(1, int(img.height * max_w / float(img.width)))
        img = img.resize((max_w, new_h), Image.Resampling.LANCZOS)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=88, optimize=True)
    image_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    return [
        ImageContent(type="image", data=image_b64, mimeType="image/jpeg"),
        TextContent(type="text", text=f"mode: {mode}\nwindow_title: {win_title or '(fullscreen)'}"),
    ]


if __name__ == "__main__":
    mcp.run(transport="stdio")
