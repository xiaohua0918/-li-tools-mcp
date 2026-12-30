# Chrome DevTools MCP
- 包 chrome-devtools-mcp 1.17.0，BSD-3-Clause，Google Chrome 团队官方
- 安装：~/workspace/custom-connectors/custom.chrome-devtools/node_modules/.bin/chrome-devtools-mcp
- 遥测默认开，启动必须加 --no-usage-statistics --no-performance-crux，并设 CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS=1 CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS=1
- 需要 Chrome stable+ 与 Node LTS（本机 Node v24 有，Chrome 未装，Playwright 系统 Chrome 待补）
- 风险：暴露浏览器内容给 MCP 客户端，网络工具返回 Cookie 头；只用隔离 profile，不接日常 Chrome
- 2026-12-24 Li 批准安装；a11y-debugging 等 8 个官方 skill 在仓库 skills/ 目录
