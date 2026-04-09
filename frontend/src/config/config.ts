// src/config.ts —— 新建一个配置文件

// 桌面端和 Web 端都通过 localhost 访问后端
// 如果需要动态端口，可以通过 Electron 的 IPC 通信传递
export const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'