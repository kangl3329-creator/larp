import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import AutoImport from 'unplugin-auto-import/vite';
import Components from 'unplugin-vue-components/vite';
import { ElementPlusResolver } from 'unplugin-vue-components/resolvers';
import { visualizer } from 'rollup-plugin-visualizer';
import { ViteImageOptimizer } from 'vite-plugin-image-optimizer';
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  base: '/zjs-larp',
  plugins: [
    tailwindcss(),
    vue(),
    visualizer({
      open: false, // 打包后自动打开报告
      gzipSize: true,
      brotliSize: true,
    }),
    ViteImageOptimizer({
      /* pass your config */
    }),
    AutoImport({
      resolvers: [ElementPlusResolver()],
    }),
    Components({
      resolvers: [ElementPlusResolver()],
    }),
  ],
  resolve: {
    extensions: ['.js', '.vue', '.json', 'jpg', 'ico'],
    alias: {
      '@': '/src',
    }
  },
  build: {
    sourcemap: false,
    terserOptions: {
      compress: {
        keep_fnames: true, // 保留函数名
      },
      mangle: {
        keep_fnames: true, // 保留函数名
      },
    },
  },
  server: {
    host: '0.0.0.0',//方便真机调试
    proxy: {
      '/resource/': {
        target: 'http://172.27.32.224:8080/resource',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/resource/, ''),
      },
    },
  }
})