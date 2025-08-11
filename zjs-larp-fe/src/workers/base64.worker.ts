// 这个文件运行在一个完全独立的后台线程中

self.onmessage = async (event) => {
  const blob = event.data;

  if (!blob) {
    self.postMessage({ error: 'No blob received' });
    return;
  }

  try {
    // FileReader 在 Worker 中是可用的
    const reader = new FileReader();
    
    reader.onloadend = () => {
      // 当转换完成时，将结果（Base64字符串）发送回主线程
      self.postMessage({ base64: reader.result });
    };

    reader.onerror = () => {
      // 如果转换失败，将错误信息发回主线程
      self.postMessage({ error: 'Failed to read blob as Data URL' });
    };

    // 开始执行转换
    reader.readAsDataURL(blob);

  } catch (e) {
    self.postMessage({ error: e.message });
  }
};