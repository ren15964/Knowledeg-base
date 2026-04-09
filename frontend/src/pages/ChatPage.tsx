import { useState, useRef, useEffect } from 'react'
import { useChat } from '../hooks/useChat'       // 导入自定义聊天 Hook
import FileUpload from '../components/FileUpload' // 导入文件上传组件

export default function ChatPage() {
  // 从 useChat Hook 中解构出需要的状态和方法
  const { messages, loading, streamingText, sendMessage } = useChat()
  const [input, setInput] = useState('')                    // 输入框的文本内容
  const messagesEndRef = useRef<HTMLDivElement>(null)        // 指向消息列表底部的 DOM 引用

  // useEffect：副作用钩子，当 messages 或 streamingText 变化时自动滚动到底部
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })  // 平滑滚动
  }, [messages, streamingText])  // 依赖数组：只在这两个值变化时执行

  // 发送消息的处理函数
  const handleSend = () => {
    if (!input.trim() || loading) return  // 空内容或加载中时不发送
    sendMessage(input)                    // 调用 Hook 中的发送方法
    setInput('')                          // 清空输入框
  }

  // 键盘事件：按 Enter 发送（Shift+Enter 换行）
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()  // 阻止默认的换行行为
      handleSend()
    }
  }

  // JSX：React 的模板语法，看起来像 HTML 但实际是 JavaScript
  return (
    <div className="chat-container">
      {/* 文档上传区域组件 */}
      <FileUpload />

      {/* 消息列表区域 */}
      <div className="chat-messages">
        {/* .map() 遍历消息数组，为每条消息渲染一个气泡 */}
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>  {/* 根据角色应用不同样式 */}
            <div className="message-content">{msg.content}</div>
            {/* 如果有引用来源，显示来源信息 */}
            {msg.sources && msg.sources.length > 0 && (
              <div className="sources">📎 来源：{msg.sources.join('、')}</div>
            )}
          </div>
        ))}

        {/* 正在流式输出时，显示一个实时更新的 AI 消息气泡 */}
        {loading && (
          <div className="message assistant">
            <div className="message-content">
              {streamingText || '思考中...'}  {/* 还没收到文字时显示「思考中」 */}
            </div>
          </div>
        )}
        {/* 不可见的占位元素，用于自动滚动定位到底部 */}
        <div ref={messagesEndRef} />
      </div>

      {/* 底部输入区域 */}
      <div className="chat-input">
        <input
          value={input}                              // 受控组件：值由 state 控制
          onChange={(e) => setInput(e.target.value)}  // 输入时更新 state
          onKeyDown={handleKeyDown}                   // 监听键盘事件
          placeholder="输入你的问题..."                 // 占位提示文字
          disabled={loading}                          // 加载时禁用输入
        />
        <button onClick={handleSend} disabled={loading || !input.trim()}>
          发送
        </button>
      </div>
    </div>
  )
}