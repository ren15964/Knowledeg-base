const { app, BrowserWindow } = require('electron')
const { spawn } = require('child_process')
const path = require('path')

let mainWindow = null
let pythonProcess = null

// ========== 启动 Python 后端 ==========
function startBackend() {
  // 判断是否为打包后的生产环境
  const isProd = app.isPackaged

  if (isProd) {
    // 生产环境：使用打包好的 Python 可执行文件（PyInstaller 打包）
    const backendPath = path.join(process.resourcesPath, 'backend', 'main')
    pythonProcess = spawn(backendPath, [], {
      cwd: path.join(process.resourcesPath, 'backend'),
    })
  } else {
    // 开发环境：直接用 uvicorn 启动
    pythonProcess = spawn('python', ['-m', 'uvicorn', 'app.main:app', '--port', '8000'], {
      cwd: path.join(__dirname, '..', '..', 'backend'),
    })
  }

  // 打印后端日志到 Electron 控制台（方便调试）
  pythonProcess.stdout?.on('data', (data) => console.log(`[Backend] ${data}`))
  pythonProcess.stderr?.on('data', (data) => console.error(`[Backend] ${data}`))
  pythonProcess.on('close', (code) => console.log(`[Backend] 进程退出，代码: ${code}`))
}

// ========== 创建主窗口 ==========
function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1000,
    height: 700,
    title: '📚 个人知识库',
    webPreferences: {
      nodeIntegration: false,       // 安全：禁止渲染进程使用 Node.js API
      contextIsolation: true,       // 安全：隔离渲染进程上下文
    },
  })

  const isProd = app.isPackaged
  if (isProd) {
    // 生产环境：加载打包好的前端 HTML 文件
    mainWindow.loadFile(path.join(__dirname, '..', 'dist', 'index.html'))
  } else {
    // 开发环境：加载 Vite 开发服务器
    mainWindow.loadURL('http://localhost:5173')
    mainWindow.webContents.openDevTools()  // 自动打开开发者工具
  }

  mainWindow.on('closed', () => { mainWindow = null })
}

// ========== 应用生命周期 ==========
app.whenReady().then(() => {
  startBackend()    // 先启动后端
  createWindow()    // 再创建窗口

  // macOS 特殊处理：点击 Dock 图标时重新创建窗口
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow()
  })
})

// 所有窗口关闭时退出应用
app.on('window-all-closed', () => {
  // 终止 Python 后端进程
  if (pythonProcess) {
    pythonProcess.kill()
    pythonProcess = null
  }
  // macOS 上通常不退出应用（用户习惯），但知识库应用退出更合理
  app.quit()
})