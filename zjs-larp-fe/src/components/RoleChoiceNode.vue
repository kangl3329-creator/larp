<template>
  <div class="bg-container">
    <div class="material text-blue-400">
      <div class="scene_title" v-html="content.title" v-show="content.title"></div>
    </div>
    <div class="interaction-area">
      <!-- 角色选择单独拎出来 -->
      <div class="option-container option-role-choice">
        <el-radio-group v-model="selectedOption" class="checkbox-group">
          <el-radio-button v-for="(option, index) in choices" :key="index" :value="option.state"
            class="role-choice-item">
            <div class="btn-container flex items-center bg-gradient-to-br mt-0"
              :class="roleChoiceClass[index]['btn-container']">
              <Angry class="icon-container h-8 flex-1/5 p-1" :class="roleChoiceClass[index]['icon-container']"
                v-if="index == 0" />
              <Building class="icon-container h-8 flex-1/5 p-1" :class="roleChoiceClass[index]['icon-container']"
                v-if="index == 1" />
              <Newspaper class="icon-container h-8 flex-1/5 p-1" :class="roleChoiceClass[index]['icon-container']"
                v-if="index == 2" />
              <div class="text-container flex-4/5 py-4 pr-5">
                <div class="text-base font-bold" :class="roleChoiceClass[index]['role-container']">{{ option.role }}
                </div>
                <div class="text-gray-700 font-normal mt-1.5">{{ option.target }}</div>
              </div>
            </div>
          </el-radio-button>
        </el-radio-group>
      </div>
      <larp-button class="submit" :btnClick="handleSubmit" :disabled="submitInActive">继续</larp-button>
    </div>
  </div>
</template>
<script setup lang="ts">
import { Angry, Building, Newspaper } from 'lucide-vue-next';
import { onBeforeMount, onMounted, onUnmounted, ref } from "vue";
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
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
let roleName: any = "gov_staff";
const selectedOption = ref("");
const choices = ref([])
const content = ref({
  imgs: [],
  texts: [],
  textsTypewriter: false,
  title: "",
  chapter: "",
  reward: {},
  choiceProgress: "",
});
let scene;
const roleChoiceClass = [
  {
    'btn-container': 'from-red-300 to-red-100',
    'icon-container': 'text-red-700',
    'role-container': 'text-red-700'
  },
  {
    'btn-container': 'from-blue-300 to-blue-100',
    'icon-container': 'text-blue-700',
    'role-container': 'text-blue-700'
  },
  {
    'btn-container': 'from-purple-300 to-purple-100',
    'icon-container': 'text-purple-700',
    'role-container': 'text-purple-700'
  }
];

const submitInActive = computed(() => {
  return selectedOption.value.length <= 0
});

onBeforeMount(() => {
  eventBus.on("role_choice_node", (data) => {
    handleData(data);
  });
});

onMounted(() => {
  const query = { ...route.query };
  roleName = query.roleName;
});

onUnmounted(() => {
  eventBus.offAll();
});

const handleData = (data) => {
  scene = data;
  nodeType.value = data.node_type;
  content.value.texts = data.texts;
  content.value.textsTypewriter = data.texts_typewriter;
  content.value.imgs = data.imgs;
  content.value.title = data.title;
  content.value.chapter = data.chapter;
  content.value.choiceProgress = data.attachment.progress;
  selectedOption.value = '';
  choices.value = [

    {
      state: 0,
      role: '红方：（质疑批评者）',
      target: '目标：利用负面曝光等手段，降低政府公信力，扩大负面舆情影响。'
    },
    {
      state: 1,
      role: "蓝方：（政府机构）",
      target: '目标：凭借正面引导等官方手段，维护公信力，平息负面舆情，引导舆论向正面。',
    },
    {
      state: 2,
      role: "中立方：（专家媒体）",
      target: '目标：独立调查，提供客观分析，引导公众理性思考，促使真相浮出水面。',
    }
  ]
};

const handleSubmit = async (event) => {
  let submittedStates = selectedOption.value;
  const roleMap = {
    0: "red_side",
    1: "blue_side",
    2: "neutral_side",
  };
  roleName = roleMap[submittedStates];
  const query = { ...route.query };
  query["roleName"] = roleName;
  router.replace({ query });
  eventBus.emit("submitState", {
    scene,
    // 这个变量名是不可以修改的，GameRoom中监听的就是这个变量名称
    submittedStates,
  });
};
</script>
<style scoped>
.game-room {
  .bg-container {
    flex: 2;
    background: #fff;
    border-radius: 8px;
    padding: 10px 10px;
    padding-top: 0;

    .material {
      .scene_title {
        margin-top: 30px;
        text-align: center;
        font-size: 18px;
        font-weight: bold;
      }

      line-height: normal;
      font-size: 14px;
      border-radius: 8px;
      margin-bottom: 10px;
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

  .option-role-choice {
    &.option-container {
      padding: 20px 30px;

      .choice-item {
        margin-bottom: 20px !important;
      }
    }
  }

  .option-container {
    display: flex;
    flex-direction: column;
    min-height: 100px;

    .group-options {
      display: flex;
      flex-direction: column;
      background: #edeef0;
      margin-bottom: 10px;
      padding: 8px 30px;

      &:last-child {
        margin-bottom: 0;
      }
    }

    .group-name {
      line-height: 16px;
      font-size: 16px;
      font-weight: bold;
    }

    .checkbox-group {
      width: 100%;
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      justify-content: flex-start;

      :deep(.el-radio-button__inner),
      :deep(.el-checkbox-button__inner) {
        width: 60vw;
        color: #fff;
        text-align: left;
        border-radius: 10px;
        display: block;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: normal;
        line-height: normal;
        padding: 0px;
        white-space: pre-line;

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
        margin-top: 4px;
      }

      .role-choice-item :deep(.el-radio-button__inner) {
        margin-top: 10px !important;
        background: transparent !important;
        padding: 0 !important;
        /* background: transparent !important; */
      }
    }
  }
}
</style>
