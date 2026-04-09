import { useState, useCallback, useRef } from 'react'
// useState: 管理组件状态（数据变化时自动重新渲染）
// useCallback: 缓存函数，避免每次渲染都创建新函数
// useRef: 创建一个「引用」，值改变时不会触发重新渲染
import { fetchSSE } from '../utils/sse'  // 导入 SSE 工具函数
import { API_BASE } from '../config/config'  // 导入后端地址常量


// 定义消息的类型结构（TypeScript 接口）
export interface Message {
  role: 'user' | 'assistant'  // 消息角色：用户 或 AI助手
  content: string              // 消息内容
  sources?: string[]           // 可选：引用的文档来源列表
}

/**
 * 自定义 Hook：封装聊天相关的所有状态和逻辑。
 * Hook 是 React 的一种代码复用模式，以 use 开头命名。
 * 使用方只需调用 useChat() 就能获得消息列表、发送函数等。
 */
export function useChat() {
  const [messages, setMessages] = useState<Message[]>([])    // 消息历史列表
  const [loading, setLoading] = useState(false)              // 是否正在等待回复
  const [streamingText, setStreamingText] = useState('')     // 当前正在流式输出的文本
  const streamingRef = useRef('')  // 用 ref 追踪实时文本（ref 更新不触发重渲染，性能更好）

  // useCallback 包裹发送消息的函数，只在 messages 或 loading 变化时重新创建
  const sendMessage = useCallback(async (question: string) => {
    if (!question.trim() || loading) return  // 空消息或正在加载时，不发送

    // 创建用户消息对象，添加到消息列表
    const userMsg: Message = { role: 'user', content: question }
    setMessages((prev) => [...prev, userMsg])  // ...prev 展开旧消息，再加上新消息
    setLoading(true)           // 标记为加载中
    setStreamingText('')       // 清空上一次的流式文本
    streamingRef.current = ''  // 同步清空 ref

    // 构建对话历史：取最近 6 条消息（约 3 轮对话），格式化为文本发给后端
    const history = messages
      .slice(-6)               // 取最后 6 条
      .map((m) => `${m.role === 'user' ? '用户' : '助手'}: ${m.content}`)  // 格式化
      .join('\n')              // 用换行符拼接

    // 调用 SSE 流式接口
    await fetchSSE(
      `${API_BASE}/api/chat/stream`,           // 流式对话接口 URL
      { question, chat_history: history },      // 请求体：问题 + 历史
      (token) => {
        // 每收到一个 token 的回调：累加到 ref 并更新状态触发 UI 刷新
        streamingRef.current += token
        setStreamingText(streamingRef.current)
      },
      () => {
        // 流式输出完毕的回调：将完整回答存入消息列表
        const finalText = streamingRef.current
        setMessages((prev) => [
          ...prev,
          { role: 'assistant', content: finalText },  // 添加 AI 的完整回答
        ])
        setStreamingText('')   // 清空流式文本
        setLoading(false)      // 标记加载完成
      }
    )
  }, [messages, loading])

  // 返回状态和方法，供组件使用
  return { messages, loading, streamingText, sendMessage }
}