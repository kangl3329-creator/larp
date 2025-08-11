<template>
    <div class="flex flex-col items-center justify-center h-screen">
        <div class="flex flex-col items-center" v-if="!gameCreated">
            <div class="mb-5">请输入有效时间（单位小时，默认2小时）</div>
            <el-input class="input-item mb-5" autocomplete="off" placeholder="请输入有效时长" v-model="expireHour" />
            <LarpButton :btnClick="createGame" :disabled="loading" class="submit w-full" type="primary">创建游戏
            </LarpButton>
        </div>

        <div class="flex flex-col items-center" v-else>
            <div class="success-text mb-5">游戏创建成功！</div>
            <qrcode-vue :value="gameLink" :size="200" level="H" render-as="svg" class="mb-5" />
            <LarpButton :btnClick="copyLink" :disabled="false" class="w-full" type="primary">复制链接</LarpButton>
        </div>

    </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { createToken } from '@/api/game.ts'
import QrcodeVue, { QrcodeCanvas, QrcodeSvg } from 'qrcode.vue'
import LarpButton from '@/components/UI-widget/LarpButton.vue'

const loading = ref(false)
const gameCreated = ref(false)
const gameLink = ref('')
const expireHour = ref(2)


const createGame = async () => {
    // 将输入值转换为数字
    const hourValue = Number(expireHour.value)
    
    if (!hourValue) {
        message.error('请输入有效时长')
        return
    }
    if (isNaN(hourValue) || hourValue <= 0) {
        message.error('请输入有效的数字')
        return
    }
    if (hourValue > 72) {
        message.error('有效时间最多72小时，请重新设置')
        return
    }

    try {
        loading.value = true
        const response = await createToken(hourValue)
        gameLink.value = response['game_link']
        gameCreated.value = true
    } catch (error) {
        message.error('创建游戏失败，请重试')
    } finally {
        loading.value = false
    }
}

const copyLink = async () => {
    try {
        // await navigator.clipboard.writeText(gameLink.value);
        // message.success('链接已复制到剪贴板')

        const success = await copyWithoutClipboardAPI(gameLink.value);
        if (success) message.success('链接已复制到剪贴板');
    } catch (err) {
        console.error(err)
        message.error('复制失败，请手动复制')
    }
}

const copyWithoutClipboardAPI = async (text) => {
    // 创建隐藏的 textarea 元素
    const textarea = document.createElement('textarea');
    textarea.value = text;
    textarea.style.position = 'fixed';  // 防止页面滚动
    textarea.style.top = '-9999px';
    document.body.appendChild(textarea);

    // 聚焦并选中文本
    textarea.select();
    textarea.setSelectionRange(0, textarea.value.length); // 兼容移动端

    try {
        // 使用旧版 execCommand 复制
        const success = document.execCommand('copy');
        if (!success) throw new Error('复制失败');
        return true;
    } catch (err) {
        console.error('复制失败:', err);
        return false;
    } finally {
        // 清理临时元素
        textarea.remove();
    }
}
</script>