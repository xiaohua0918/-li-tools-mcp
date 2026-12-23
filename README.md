# li-tools-mcp

Small MCP tools: image_info (image size/format), text_count (CJK/EN word count).

## MCP 服务配置

```json
{
  "mcpServers": {
    "li-tools": {
      "command": "python3",
      "args": ["server.py"]
    }
  }
}
```

## 工具

- `image_info`: 入参 image_base64，返回宽高与格式
- `text_count`: 入参 text，返回中文字数与英文词数
