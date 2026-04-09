/**
 * SSE（Server-Sent Events）客户端工具函数
 * 用于接收后端流式推送的数据（打字机效果的核心）
 * 
 * @param url      - 后端流式接口地址
 * @param body     - POST 请求体（包含用户问题等）
 * @param onToken  - 每收到一个文字片段时的回调函数
 * @param onDone   - 全部接收完毕后的回调函数（可选）
 */
export async function fetchSSE(
  url: string,
  body: Record<string, unknown>,
  onToken: (token: string) => void,
  onDone?: () => void
) {
  // 发送 POST 请求到后端流式接口
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },  // 告诉后端：请求体是 JSON 格式
    body: JSON.stringify(body),                        // 将 JS 对象转为 JSON 字符串
  })

  // 获取响应体的可读流读取器（用于逐块读取数据）
  const reader = response.body?.getReader()
  const decoder = new TextDecoder()  // 将二进制数据解码为字符串

  if (!reader) return  // 如果没有响应体，直接返回

  // 无限循环，持续读取流数据，直到读完
  while (true) {
    const { done, value } = await reader.read()  // 读取一块数据
    if (done) break  // done=true 表示流已结束

    const text = decoder.decode(value)  // 将二进制块解码为文本
    // SSE 格式：每条消息以 "data: " 开头，过滤出有效的数据行
    const lines = text.split('\n').filter((line) => line.startsWith('data: '))

    for (const line of lines) {
      const data = line.slice(6)  // 去掉 "data: " 前缀，获取实际数据
      if (data === '[DONE]') {
        // 收到结束标志，调用完成回调
        onDone?.()
        return
      }
      try {
        const parsed = JSON.parse(data)           // 将 JSON 字符串解析为对象
        if (parsed.token) onToken(parsed.token)   // 取出 token 字段，调用回调显示到页面
      } catch {return}  // 解析失败则静默忽略（可能是不完整的数据块）
    }
  }
}