import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

// 開發時前端在 5173、後端在 8020。proxy 會把這些路徑轉給後端，就不會遇到 CORS 問題。
const backend = 'http://127.0.0.1:8020'

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      '/work-orders': backend, '/lots': backend, '/cases': backend, '/spirit': backend, '/planning': backend,
    },
  },
})
