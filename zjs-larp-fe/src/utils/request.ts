// src/utils/request.ts
import axios, {
  type AxiosInstance,
  type AxiosRequestConfig,
  type InternalAxiosRequestConfig
} from 'axios'
import { AxiosHeaders } from 'axios'
import config from '@/config/config.ts'
import { generateSignature } from '@/utils/sign.ts'

const request: AxiosInstance = axios.create({
  baseURL: `${config.baseUrl}`,
  timeout: 300000
})

const errorHandler = error => {
    //TODO: 错误处理
}

// 修正后的请求拦截器
request.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // 跳过不需要签名的请求
    if (config.url?.startsWith('/test')) {
      return config
    }

    try {
      // 生成签名并合并配置（使用类型断言）
      const signedConfig = generateSignature(config as AxiosRequestConfig)
      
      // 处理 Headers 类型兼容性
      const headers = new AxiosHeaders({
        ...config.headers,
        ...signedConfig.headers
      })

      return {
        ...signedConfig,
        headers
      } as InternalAxiosRequestConfig
    } catch (error) {
      return Promise.reject(error)
    }
  }, 
  errorHandler
)

request.interceptors.response.use(response => {
    return Promise.resolve(response.data)
}, errorHandler)

export default request
