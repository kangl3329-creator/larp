<template>
  <div class="bg-container">
    <div class="material">
      <!-- <div class="scene_title" v-html="content.title" v-show="content.title"></div> -->
      <div class="img-container" v-for="img in content.imgs">
        <img :src="img" alt="Image" class="img" :class="{ 'ratio-img': !imgFull(img) }" />
        <div
          class="absolute -bottom-3 left-1/2 transform -translate-x-1/2 bg-white px-5 py-1.5 rounded-full shadow-md text-xs font-medium text-gray-700 border border-gray-100">
          {{ content.title }}
        </div>
      </div>
      <div class="typewriter-container">
        <div v-typewriter="{ active: content.textsTypewriter, html: content.texts }" class="leading-normal"></div>
      </div>
      <div v-if="content.question"
        class="typewriter-container rounded-lg border-l-4 border-blue-500 px-1 py-1 bg-blue-50 mt-6 mb-4 flex items-center">
        <CircleHelp class="text-blue-500 mr-1 shrink-0 h-4" />
        <div v-typewriter="{ active: content.textsTypewriter, html: content.question }" class="leading-normal"></div>
      </div>

    </div>
    <div class="interaction-area">
      <!-- 选项按钮 -->
      <div class="option-container">
        <div class="progress-container flex items-center">
          <div class="choice-progress bg-blue-400" v-if="content.choiceProgress.total > 0">
            {{ content.choiceProgress.text }} {{ content.choiceProgress.index }} / {{ content.choiceProgress.total }}
          </div>
          <div class="flex space-x-1 ml-10">
            <div v-for="(_, index) in new Array(content.choiceProgress.total)" class="w-4 h-0.5 rounded-full"
              :class="[index === content.choiceProgress.index - 1 ? 'bg-blue-500' : 'bg-gray-300']">
            </div>
          </div>
        </div>
        <el-checkbox-group v-if="choiceObj.choice_type == 'multi'" v-model="selectedOptions" class="checkbox-group"
          :max="choiceObj.choice_limit">
          <el-checkbox-button v-for="(option, index) in choiceObj.choices" :key="index" :label="option.btn"
            :value="option.state" class="choice-item"></el-checkbox-button>
        </el-checkbox-group>
        <!-- 单选 -->
        <el-radio-group v-else v-model="selectedOptions" class="checkbox-group">
          <el-radio-button v-for="(option, index) in choiceObj.choices" :key="index" :label="option.btn"
            :value="option.state" class="choice-item"></el-radio-button>
        </el-radio-group>
      </div>
      <larp-button class="submit" :btnClick="handleSubmit" :disabled="submitInActive">提交</larp-button>
    </div>
  </div>
</template>
<script setup lang="ts">
import { onBeforeMount, onMounted, onUnmounted, ref, nextTick } from "vue";
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { shuffle } from "lodash-es";
import { CircleHelp } from 'lucide-vue-next';
import { imgFull } from "@/components/Game.ts";
import LarpButton from "@/components/UI-widget/LarpButton.vue";
import EventBus from "@/utils/bus.ts";

const eventBus = new EventBus();
const router = useRouter();
const route = useRoute();
const props = defineProps({
  ws: {
    type: WebSocket,
  },
});
const nodeType = ref("");
const nodeName = ref("");
const selectedOptions = ref([]);
const content = ref({
  imgs: [],
  texts: [],
  question: "",
  textsTypewriter: false,
  title: "",
  chapter: "",
  reward: {},
  choiceProgress: {
    text: "",
    index: 0,
    total: 0,
  },
});
let scene;
const choiceObj = ref({
  choices: [],
  choice_type: "",
  choice_limit: 0,
});

const submitInActive = computed(() => {
  return selectedOptions.value.length <= 0;
});

onBeforeMount(() => {
  eventBus.on("choice_node", async (data) => {
    selectedOptions.value = [];
    choiceObj.value.choices = [];
    await nextTick();
    handleData(data);
  });
});

onMounted(() => {
  
});

onUnmounted(() => {
  eventBus.offAll();
});

const handleChoices = (choices) => {
  const letterMap = {
    0: "A",
    1: "B",
    2: "C",
    3: "D",
  };
  choices = shuffle(choices);
  choices.forEach((choice, index) => {
    choices[index].btn = letterMap[index] + ". " + choice.btn;
  });
  return choices;
};

const handleData = (data) => {
  scene = data;
  nodeType.value = data.node_type;
  nodeName.value = data.node_name;
  content.value.texts = data.texts.filter((ele, index, arr) => { 
    return !/问题：/.test(ele) 
  });
  if (content.value.texts.length == 0) {
    content.value.question = data.texts.filter((ele, index, arr) => { return /问题：/.test(ele) }).join('');
  } else {
    content.value.question = '';
  }
  
  content.value.textsTypewriter = data.texts_typewriter;
  content.value.imgs = data.imgs;
  content.value.title = data.title;
  content.value.chapter = data.chapter;
  let progress = data.attachment.progress.split('：');
  content.value.choiceProgress.text = progress[0];
  progress = progress[1].split('/');
  content.value.choiceProgress.index = parseInt(progress[0]);
  content.value.choiceProgress.total = parseInt(progress[1]);

  // 选项
  if (data.choices.length > 0) {
    data.choices = handleChoices(data.choices);
    choiceObj.value.choices = data.choices;
    choiceObj.value.choice_limit = data.choice_limit;
    choiceObj.value.choice_type = data.choice_type;
    selectedOptions.value = [];
  }

  eventBus.on("typewriter-finished", (order) => {
    content.value.question = data.texts.filter((ele, index, arr) => { return /问题：/.test(ele) }).join('');
  });

};

const handleSubmit = async (event) => {
  let submittedStates: string | [];
  if (choiceObj.value.choice_type == "multi") {
    submittedStates = selectedOptions.value.join(",");
  } else {
    submittedStates = selectedOptions.value.toString();
  }

  if (submittedStates.length == 0) {
    submittedStates = "*";
  }
  eventBus.emit("submitState", {
    scene,
    submittedStates,
  });
};
</script>
<style lang="scss" scoped>
.game-room {
  .bg-container {
    flex: 2;
    margin-top: 10px;
    background: #fff;
    border-radius: 8px;
    padding: 10px 10px;

    .scene_title {
      text-align: center;
      font-size: 18px;
      font-weight: bold;
    }

    .material {
      line-height: normal;
      font-size: 14px;
      border-radius: 8px;
      margin-bottom: 8px;

      .img-container {
        margin-bottom: 10px;
        position: relative;

        .img {
          width: 100%;
          object-fit: cover;
          /* max-height: 200px; */
          height: auto;
          margin-top: 10px;
          border-radius: 4px;
        }

        .ratio-img {
          aspect-ratio: 16 / 9;
        }
      }

      .text_material {
        margin-bottom: 8px;
      }

      .chapter4-text {
        padding: 10px;
        border-radius: 10px;
        border: 1px solid black;
      }
    }
  }
}

.interaction-area {
  display: flex;
  flex-direction: column;

  .submit {
    position: absolute;
    bottom: 30px;
    width: 80%;
    left: 50%;
    margin-left: -40%;
  }

  .option-container {
    display: flex;
    flex-direction: column;
    min-height: 150px;

    .choice-progress {
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      color: white;
      border-radius: 16px;
      height: 20px;
      width: 90px;
    }

    .checkbox-group {
      width: 100%;
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      justify-content: flex-start;

      :deep(.el-radio-button__inner),
      :deep(.el-checkbox-button__inner) {
        width: 70vw !important;
        background: oklch(0.707 0.165 254.624)!important;
        color: #fff;
        background: #c3ddf4 !important;
        color: oklch(0.551 0.027 264.364);
        text-align: left;
        border-radius: 10px !important;
        display: block;
        overflow: hidden;
        text-overflow: ellipsis;
        /* white-space: normal; */
        line-height: normal;
        padding: 4px;
        white-space: pre-line;
      }

      :deep(.el-radio-button.is-active .el-radio-button__inner),
      :deep(.el-checkbox-button.is-checked.choice-item .el-checkbox-button__inner) {
        background-color: #409EFF !important;
        color: #fff !important;
        border-color: #409EFF !important;
      }

      :deep(.el-radio-button__original-radio),
      :deep(.el-checkbox-button__original) {
        z-index: 1;
        opacity: 1 !important;
        width: 13px !important;
        height: 13px !important;
        right: -20px !important;
        bottom: 50% !important;
        transform: translate(50%, 50%) !important;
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
        margin-top: 10px;
      }
    }
  }
}
</style>
