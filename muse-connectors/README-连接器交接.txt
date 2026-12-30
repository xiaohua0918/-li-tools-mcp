Muse 自定义连接器交接包
========================
生成日期: 2026-12-30
来源: ~/workspace/custom-connectors/

重要: 本包只含连接器文档 (CONNECTOR.md / connector.yaml) 和 helper 脚本 (bin/*.py 等),
不含任何凭证/API Key/Token。凭证绑原账号安全存储，不能共享、不能导出。
新 Muse 账号需逐个重新走安全连接流程 (Keenable/Gemini/Kaggle/Cloudflare/OpenRouter 等),
不要在聊天里粘贴密钥。

连接器清单 (13):
1. custom.amd-tokenlab - AMD Token Lab
2. custom.chrome-devtools - Chrome DevTools MCP (未含 node_modules，需 npm install)
3. custom.cloudflare - Cloudflare
4. custom.cloudflare-workers - Cloudflare Workers (仅 bin/cloudflare.py，无 CONNECTOR.md)
5. custom.context7 - Context7
6. custom.firecrawl - Firecrawl (keyless free tier)
7. custom.gemini - Gemini
8. custom.kaggle - Kaggle
9. custom.keenable - Keenable (核实优先)
10. custom.modelscope - ModelScope
11. custom.openrouter - OpenRouter
12. custom.parallel - Parallel (free, no registration)
13. custom.workers-ai - Cloudflare Workers AI

导入方法: 把 custom-connectors/ 下各目录放回新号 ~/workspace/custom-connectors/,
然后按每个 CONNECTOR.md 的连接说明重新授权。无凭证的 (Firecrawl/Parallel/Keenable keyless)
可能直接可用；需 Key 的必须重新连接后才能用。
已排除: node_modules, __pycache__, .write-lock, *.pyc
