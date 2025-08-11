<template>
    <div class="flex flex-col items-center justify-center">
        <el-progress type="dashboard" :percentage="percentage" class="text-blue-100" :height="110" :width="110">
            <template #default="{ percentage }">
                <span class="text-gray-400 text-xs">得分</span>
                <span class="text-2xl font-bold">{{ percentage }}</span>
                <span class="percentage-content text-gray-400">/100</span>
            </template>
        </el-progress>
    </div>
</template>

<script setup lang="ts">
const props = defineProps({
    percentage: {
        type: Number,
        default: 0,
    }
});
const colors = [
    { color: '#D32F2F', percentage: 20 },
    { color: '#F57C00', percentage: 40 },
    { color: '#FFC107', percentage: 60 },
    { color: '#8BC34A', percentage: 80 },
    { color: '#388E3C', percentage: 100 },
]
</script>

<style scoped></style>
