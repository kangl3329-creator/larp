<template>
  <div class="bg-container">
    <div class="material">
      <!-- 总体完成度 -->
      <div class="bg-white rounded-lg shadow-md p-4 mb-6">
        <div class="flex justify-between items-center mb-2">
          <div class="text-[16px] font-bold">总体完成度</div>
          <div class="text-2xl font-bold text-blue-500">
            {{ percentage * 100 }}%
          </div>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-2.5">
          <div class="bg-blue-500 h-2.5 rounded-full" :style="{ width: `${percentage * 100}%` }"></div>
        </div>
      </div>

      <!-- 章节列表 -->
      <div class="space-y-4">
        <div v-for="(chapter, index) in completedChapters" :key="index"
          class="bg-white rounded-lg shadow-md overflow-hidden relative">
          <!-- 章节内容 -->
          <div class="flex px-4 py-2" :class="[chapter.completed ? getChapterColor(index).bg : 'bg-gray-100']">
            <!-- 完成/未完成图标 -->
            <div class="w-8 h-8 rounded-lg flex items-center justify-center mr-4"
              :class="[chapter.completed ? getChapterColor(index).border : 'bg-gray-200']">
              <!-- 完成图标 -->
              <svg v-if="chapter.completed" class="w-4 h-4" :class="getChapterColor(index).icon" fill="none" stroke="currentColor"
                viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
              </svg>
              <!-- 未完成图标 -->
              <svg v-else class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor"
                viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
            </div>

            <!-- 章节信息 -->
            <div class="flex-1" :class="{'opacity-60': !chapter.completed}">
              <div class="text-[14px] font-bold mb-1.5" :class="{'text-gray-500': !chapter.completed}">{{ chapter.chapter_title }}</div>
              <div class="text-[12px] text-gray-600 mb-1">{{ chapter.brief }}</div>
              <div class="flex justify-between items-center">
                <div class="text-[10px] font-bold" :class="{'text-gray-500': !chapter.completed}">得分: {{ chapter.score }}/100</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="interaction-area">
      <larp-button class="submit" :btnClick="handleSubmit">继续</larp-button>
    </div>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue";
import { onBeforeMount, onUnmounted, computed } from "vue";
import LarpButton from "@/components/UI-widget/LarpButton.vue";
import EventBus from "@/utils/bus.ts";

const eventBus = new EventBus();

let scene = null;

interface ChapterItem {
  chapter: string;
  chapter_title: string;
  brief: string;
  completed: boolean;
  score: number;
}

const completedChapters = ref<ChapterItem[]>([]);
const percentage = computed(() => {
  return completedChapters.value.filter((chapter) => chapter.completed).length / completedChapters.value.length
});

// 章节颜色配置
const chapterColors = [
  { bg: 'bg-blue-50', border: 'bg-blue-100', icon: 'text-blue-500' },
  { bg: 'bg-green-50', border: 'bg-green-100', icon: 'text-green-500' },
  { bg: 'bg-purple-50', border: 'bg-purple-100', icon: 'text-purple-500' },
  { bg: 'bg-yellow-50', border: 'bg-yellow-100', icon: 'text-yellow-500' },
  { bg: 'bg-red-50', border: 'bg-red-100', icon: 'text-red-500' }
];

// 获取章节颜色
const getChapterColor = (index: number) => {
  return chapterColors[index % chapterColors.length];
};

onBeforeMount(() => {
  eventBus.on("completed_summary_node", (data) => {
    handleData(data);
  });
});

onUnmounted(() => {
  eventBus.offAll();
});

const handleData = (data) => {
  scene = data;
  completedChapters.value = data.attachment.completed_chapters;
};

const handleSubmit = async (event) => {
  const submittedStates = "*";
  eventBus.emit("submitState", {
    scene,
    submittedStates,
  });
};
</script>
<style scoped>
.submit {
  position: absolute;
  bottom: 30px;
  width: 80%;
  left: 50%;
  margin-left: -40%;
}
</style>
