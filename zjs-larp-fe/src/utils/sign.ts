// src/utils/signature.ts
import CryptoJS from 'crypto-js';
import { AxiosRequestConfig } from 'axios';

// 配置信息（建议放在环境变量中）
const API_CONFIG = {
  secret: 'larp_zjs_8343890',
  ttl: 300 // 签名有效期
};

// 生成随机字符串
function generateNonce(length = 16): string {
  return CryptoJS.lib.WordArray.random(length / 2).toString(CryptoJS.enc.Hex);
}

// 构建签名字符串
function buildSignString(config: AxiosRequestConfig, timestamp: string, nonce: string): string {
  const url = new URL(config.url || '', window.location.origin);
  
  // 处理查询参数
  const queryParams = Array.from(url.searchParams.entries())
    .sort((a, b) => a[0].localeCompare(b[0]));
  const queryStr = queryParams.map(([k, v]) => `${k}=${v}`).join('&');

  // 处理请求体
  let body = '';
  if (config.data) {
    if (typeof config.data === 'string') {
      body = config.data;
    } else if (config.data instanceof FormData || config.data instanceof URLSearchParams) {
      body = config.data.toString();
    } else {
      body = JSON.stringify(config.data);
    }
  }

  // 按顺序拼接要素
  const elements = [
    queryStr,
    body,
    timestamp,
    nonce
  ];

  return elements.join('\n');
}

// 生成签名
export function generateSignature(config: AxiosRequestConfig): AxiosRequestConfig {
  const timestamp = Math.floor(Date.now() / 1000).toString();
  const nonce = generateNonce();
  
  // 构建签名字符串
  const signStr = buildSignString(config, timestamp, nonce);
  
  // 计算 HMAC-SHA256
  const signature = CryptoJS.HmacSHA256(signStr, API_CONFIG.secret).toString(CryptoJS.enc.Hex);

  // 添加请求头
  config.headers = {
    ...config.headers,
    'X-TIMESTAMP': timestamp,
    'X-NONCE': nonce,
    'X-SIGNATURE': signature
  };

  return config;
}