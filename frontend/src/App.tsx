import ChatPage from './pages/ChatPage'  // 导入聊天页面组件
import './App.css'                        // 导入全局样式

/**
 * App 根组件：整个应用的最外层容器。
 * React 应用从这个组件开始渲染，所有其他组件都嵌套在其中。
 */
export default function App() {
  return (
    <div className="app">
      {/* 顶部标题栏 */}
      <header className="app-header">
        <h1>📚 个人知识库</h1>
      </header>
      {/* 主体内容区：放置聊天页面组件 */}
      <main>
        <ChatPage />
      </main>
    </div>
  )
}