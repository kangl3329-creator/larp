<template>
  <div class="bg-container">
    <div style="display: flex; justify-content: center; font-weight: bold; font-size: 30px">
      演练流程
    </div>
    <div class="interaction-area">
      <div class="description">演练章节:</div>
      <!-- 选项按钮 -->
      <div class="option-container">
        <!-- 多选 -->
        <el-checkbox-group v-model="selectedOptions" class="checkbox-group">
          <el-checkbox-button v-for="(option, index) in choices" :key="index" :label="option.btn" :value="option.state"
            :disabled="disabledOptions.includes(option.state)" class="choice-item" />
        </el-checkbox-group>
      </div>
      <div class="description">演练时长:</div>
      <div class="description"><span class="time-desc">整体时长：45分钟</span></div>
      <larp-button class="submit" :btnClick="handleSubmit" :disabled="submitInActive">继续</larp-button>
    </div>
  </div>
</template>
<script setup lang="ts">
import { onMounted, onBeforeMount, onUnmounted, ref } from "vue";
import { computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import LarpButton from "@/components/UI-widget/LarpButton.vue";
import EventBus from "@/utils/bus.ts";

const eventBus = new EventBus();
const selectedOptions = ref([]);
const disabledOptions = ref([]);
const choices = ref([]);
const content = ref({
  imgs: [],
  texts: [],
  textsTypewriter: false,
  title: "",
  chapter: "",
  reward: {},
});
let scene;

const submitInActive = computed(() => {
  let _submitInActive = false;
  const selectedList = []
  selectedOptions.value.forEach((item) => {
    if (!disabledOptions.value.includes(item)) {
      selectedList.push(item)
    }
  });
  console.log(selectedList)
  if (selectedList.length == 0) {
    _submitInActive = true;
  }
  return _submitInActive;
});

onBeforeMount(() => {
  eventBus.on("chapter_choice_node", (data) => {
    handleData(data);
  });
});

onUnmounted(() => {
  eventBus.offAll();
  selectedOptions.value = [];
});

const handleData = (data) => {
  scene = data;
  selectedOptions.value = data.attachment.completed_chapters.filter((item) => {
    return item.completed;
  }).map((item) => { return item.id });
  disabledOptions.value = data.attachment.completed_chapters.filter((item) => {
    return item.completed;
  }).map((item) => { return item.id });
  choices.value = data.choices;
  content.value.texts = data.texts;
  content.value.textsTypewriter = data.textsTypewriter;
  content.value.title = data.title;
  content.value.chapter = data.chapter;
};

const handleSubmit = async (event) => {
  const selectedStates = [];
  selectedOptions.value.forEach((item) => {
    if (!disabledOptions.value.includes(item)) {
      selectedStates.push(item);
    }
  });
  let submittedStates = selectedStates.join(",");
  if (submittedStates.length == 0) {
    submittedStates = "*";
  }
  eventBus.emit("submitState", {
    scene,
    submittedStates,
  });
};
</script>
<style scoped>
.bg-container {
  .interaction-area {
    margin-top: 40px;
    background: #fff;
    border-radius: 8px;
    padding: 20px 10px;
    display: flex;
    flex-direction: column;

    .submit {
      position: absolute;
      bottom: 30px;
      width: 80%;
      left: 50%;
      margin-left: -40%;
    }

    .description {
      margin-top: 10px;
      text-align: left;
      font-size: 17px;
      font-weight: bold;

      .time-desc {
        display: flex;
        justify-content: center;
        margin-top: 10px;
      }
    }

    .option-container {
      display: flex;
      flex-direction: column;

      .group-options {
        display: flex;
        flex-direction: column;
        background: #edeef0;
        margin-bottom: 10px;
        padding: 8px 30px;
      }

      .group-name {
        line-height: 16px;
        font-size: 16px;
        font-weight: bold;
      }

      .checkbox-group {
        margin-top: 10px;
        width: 100%;
        display: flex;
        flex-direction: column;

        :deep(.el-radio-button__inner),
        :deep(.el-checkbox-button__inner) {
          width: 76vw !important;
          background: #fff !important;
          color: black;
          font-size: 17px;
          font-weight: bold;
          text-align: left;
          border: none;
          display: block;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: normal;
          line-height: normal;
          padding: 14px 0;
        }

        :deep(.el-radio-button__original-radio),
        :deep(.el-checkbox-button__original) {
          z-index: 1;
          opacity: 1 !important;
          width: 13px !important;
          height: 13px !important;
          right: 30px !important;
          bottom: 50% !important;
          transform: translate(0, 50%) !important;
        }

        :deep(.el-checkbox-button__original)::after,
        :deep(.el-radio-button__original-radio)::after {
          /* 添加你想要的伪元素样式 */
          content: "选择";
          display: block;
          width: 30px;
          height: 13px;
          line-height: 13px;
          font-size: 13px;
          color: black;
          margin-left: 18px;
        }

        .choice-item {
          margin-top: 4px;
        }
      }
    }
  }
}
</style>
