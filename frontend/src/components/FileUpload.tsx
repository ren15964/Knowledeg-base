import { useState, useRef } from 'react'
import axios from 'axios'  // HTTP 请求库，用于发送文件上传请求
import { API_BASE } from '../config/config'  // 导入后端地址常量

/**
 * 文件上传组件：让用户选择并上传文档到知识库
 */
export default function FileUpload() {
  // useRef 获取隐藏的 <input type="file"> 元素的 DOM 引用
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [uploading, setUploading] = useState(false)       // 是否正在上传
  const [results, setResults] = useState<string[]>([])    // 上传结果信息列表

  // 文件选择后触发的上传处理函数
  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files          // 获取用户选择的文件列表
    if (!files?.length) return            // 没选文件则直接返回

    setUploading(true)                    // 标记为上传中
    setResults([])                        // 清空上次的结果
    const newResults: string[] = []

    // 遍历每个文件，逐个上传
    for (const file of Array.from(files)) {
      // FormData 是浏览器内置的表单数据对象，用于发送文件
      const formData = new FormData()
      formData.append('file', file)       // 将文件添加到表单数据中

      try {
        // 发送 POST 请求到后端上传接口
        const res = await axios.post(
          `${API_BASE}/api/documents/upload`,
          formData                        // axios 会自动设置 multipart/form-data 请求头
        )
        newResults.push(`✅ ${file.name}：切分为 ${res.data.chunks} 个片段`)
      } catch {
        newResults.push(`❌ ${file.name}：上传失败`)
      }
    }

    setResults(newResults)    // 更新上传结果到页面
    setUploading(false)       // 标记上传完成
    // 重置 file input 的值，这样用户可以再次选择同一个文件上传
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  return (
    <div className="upload-area">
      {/* 隐藏的文件选择器，通过按钮点击间接触发 */}
      <input
        type="file"
        ref={fileInputRef}               // 绑定 ref，方便用代码触发点击
        onChange={handleUpload}           // 选择文件后自动触发上传
        accept=".pdf,.txt,.md"            // 限制可选的文件类型
        multiple                          // 允许同时选多个文件
        hidden                            // 隐藏原生文件输入框（样式太丑）
      />
      {/* 自定义的上传按钮，点击时触发隐藏的 file input */}
      <button
        onClick={() => fileInputRef.current?.click()}  // 点击按钮 → 触发文件选择器
        disabled={uploading}
      >
        {uploading ? '上传中...' : '📄 上传文档'}       {/* 根据状态显示不同文字 */}
      </button>
      {/* 显示上传结果列表 */}
      {results.length > 0 && (
        <div className="upload-results">
          {results.map((r, i) => (
            <p key={i}>{r}</p>
          ))}
        </div>
      )}
    </div>
  )
}