import { db, vDb } from "@/utils/db.ts";
import config from "@/config/config.ts";
import EventBus from "@/utils/bus.ts";
const eventBus = new EventBus();
const chunkWhiteList = ['bgMusic']


async function downloadChunk(url, start, end) {
  const response = await fetch(url, {
    headers: {
      'Range': `bytes=${start}-${end}`
    }
  });
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }
  return await response.blob();
}

// downloadResource 改为限制并发数，而不是一次性全发，这是防止网络崩溃的最小改动
async function downloadResource(url: string, name: string, chunkSize: number = 512 * 1024) {
  try {
    const response = await fetch(url, { method: 'HEAD' });
    const totalSize = parseInt(response.headers.get('Content-Length') || '0', 10);
    const chunkCount = Math.ceil(totalSize / chunkSize);
    let downloadedSize = 0;
    const chunks: Blob[] = [];

    // 创建所有下载任务的 promise
    const downloadPromises = Array.from({ length: chunkCount }).map((_, i) => {
      const start = i * chunkSize;
      const end = Math.min(totalSize - 1, start + chunkSize - 1);
      return downloadChunk(url, start, end).then(chunk => {
        chunks[i] = chunk; // 保证顺序
        downloadedSize += chunk.size;
        eventBus.emit('addPercentage', {
          name: name,
          progress: (chunk.size / totalSize)
        });
      });
    });

    // **关键改动**: 限制并发数量，比如一次最多处理 4 个下载
    const concurrencyLimit = 4;
    for (let i = 0; i < downloadPromises.length; i += concurrencyLimit) {
      const batch = downloadPromises.slice(i, i + concurrencyLimit);
      await Promise.all(batch);
    }

    return new Blob(chunks);
  } catch (error) {
    console.error('Download failed:', error);
    throw error;
  }
}
export const saveResource = async (url: string, name: string, type: string) => {
  const existItem = await loadResource(name, type);
  if (existItem) {
    eventBus.emit('addPercentage', { name: name, progress: 1 });
    return;
  }

  let blob: Blob;
  if (chunkWhiteList.includes(name)) {
    blob = await downloadResource(url, name);
  } else {
    const response = await fetch(url);
    blob = await response.blob();
    eventBus.emit('addPercentage', { name: name, progress: 1 });
  }

  // --- **核心修改：使用 Web Worker 进行 Base64 转换** ---
  const base64 = await new Promise<string>((resolve, reject) => {
    // 注意: Vite/Webpack 等构建工具可能需要特殊语法来引入 worker
    // 例如 new Worker(new URL('./workers/base64.worker.js', import.meta.url))
    const worker = new Worker(new URL('@/workers/base64.worker.ts', import.meta.url), { type: 'module' });

    worker.onmessage = (event) => {
      if (event.data.error) {
        // 如果 worker 内部出错，我们在这里捕获并抛出异常
        console.error('Base64 Worker Error:', event.data.error);
        reject(new Error(event.data.error));
      } else {
        // 成功获取 Base64 字符串
        resolve(event.data.base64);
      }
      worker.terminate(); // 完成任务后关闭 worker
    };

    worker.onerror = (error) => {
      // 如果 worker 本身加载失败或有未捕获的错误
      console.error('Worker failed:', error);
      reject(error);
      worker.terminate();
    };

    // 将 blob 发送给 worker 去处理
    worker.postMessage(blob);
  });
  // --- **核心修改结束** ---

  // 后续逻辑完全不变
  await db.resource.put({
    name: name,
    type: type,
    base64: base64,
  });
};
export const loadResource = async (name: string, type: string) => {
  // 从IndexedDB中获取图片Blob数据
  const resource = await db.resource
    .where("name")
    .equals(name)
    .and((item) => item.type == type)
    .first();
  if (resource) {
    const base64 = resource.base64;
    return base64;
  }
};

export const fetchResource = async (name: string, type: string) => {
  let url = "";
  if (type == "img") {
    url = `${config.resourceUrl}/${name}.png`;
  } else if (type == "audio") {
    const audioMap = config.audioMap;
    const node = audioMap[name];
    url = `${config.resourceUrl}/${node.url}`;
  }
  saveResource(url, name, type);
};

export const forceClearResource = async () => {
  await vDb.v_number.clear();
  await db.resource.clear();
};

export const ifClearResource = async () => {
  try {
    const CODE_VERSION = 6;
    const version = await vDb.v_number.where("id").equals(1).first();
    if (!version || version.v_number < CODE_VERSION) {
      await vDb.v_number.put({
        id: 1,
        v_number: CODE_VERSION,
      });
      await db.resource.clear();
      return true
    }
    return false
  } catch (e) {
    console.log(e);
    // alert("您的系统版本过低，请联系开发人员");
  }
};
