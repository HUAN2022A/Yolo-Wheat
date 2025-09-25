import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import fs from 'fs'

// 获取项目根目录（假设CC-Wheat是项目根目录）
const projectRoot = path.resolve(__dirname, '..')
const photosDir = path.join(projectRoot, 'photos')

// 简单的静态文件服务插件
function servePhotos() {
  return {
    name: 'serve-photos',
    configureServer(server) {
      // 添加中间件来处理/photos路径的请求
      server.middlewares.use('/photos', (req, res, next) => {
        const imagePath = path.join(photosDir, req.url)
        
        // 检查文件是否存在
        if (fs.existsSync(imagePath) && fs.statSync(imagePath).isFile()) {
          // 设置正确的MIME类型
          const ext = path.extname(imagePath).toLowerCase()
          const mimeTypes: Record<string, string> = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif'
          }
          
          res.setHeader('Content-Type', mimeTypes[ext] || 'application/octet-stream')
          
          // 读取并发送文件
          fs.createReadStream(imagePath).pipe(res)
        } else {
          next()
        }
      })
    }
  }
}

export default defineConfig({
  plugins: [
    vue(),
    servePhotos() // 添加自定义插件来提供photos目录下的图片
  ],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:5000', // 后端API地址
        changeOrigin: true
      }
    },
    // 允许Vite访问项目目录和photos文件夹
    fs: {
      allow: [
        projectRoot,  // 包含前端项目和photos目录的根目录
        path.resolve(__dirname)  // 前端项目目录本身
      ]
    }
  },
  // 配置Vite的静态资源路径
  publicDir: 'public'
})