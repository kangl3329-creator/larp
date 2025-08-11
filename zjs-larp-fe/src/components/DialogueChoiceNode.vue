<template>
  <div class="bg-container">
    <div class="material">
      <div class="scene_title" v-html="content.title" v-show="content.title"></div>
      <div class="diag-container bg-gray-100">
        <span class="title">媒体对话</span>
        <div class="up-slide-container">
          <div
            class="diag-item"
            v-for="(text, index) in diagList"
            :class="{ 'item-left': index % 2 == 0, 'item-right': index % 2 == 1 }"
          >
            <div class="icon">
              <div class="role" v-if="index % 2 == 0">记者</div>
              <div class="role" v-if="index % 2 == 1">发言人</div>
              <img :src="index % 2 == 0 ? journalistIcon : userIcon" />
            </div>
            <div :class="{ 'diag-left': index % 2 == 0, 'diag-right': index % 2 == 1 }">
              {{ text }}
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="interaction-area">
      <!-- 选项按钮 -->
      <div class="option-container">
        <div
          v-for="(group, index) in choiceGroups"
          class="options"
          :key="index"
          :class="{ 'group-options': choiceGroups.length > 1 }"
        >
          <!-- 单选 -->
          <el-radio-group v-model="selectedOptions[index]" class="checkbox-group">
            <el-radio-button
              v-for="(option, index) in group.choices"
              :key="index"
              :label="option.btn"
              @change="chooseDiag(option.btn)"
              :value="option.state"
              class="choice-item"
            />
          </el-radio-group>
        </div>
      </div>
      <larp-button
        v-if="nodeType != 'end'"
        class="submit"
        :btnClick="handleSubmit"
        :disabled="submitInActive && choiceGroups.length > 0"
      >
        确定
      </larp-button>
    </div>
  </div>
</template>
<script setup lang="ts">
import { onBeforeMount, onMounted, onUnmounted, ref } from "vue";
import { computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { shuffle } from "lodash-es";
import { nextTick } from "vue";

import journalistIcon from "@/assets/journalist.jpeg";
import userIcon from "@/assets/user.jpeg";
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
let choiceGroups = [];
const selectedOptions = ref([]);
const content = ref({
  imgs: [],
  texts: [],
  textsTypewriter: false,
  title: "",
  chapter: "",
});
let scene;
const diagList = ref([]);
const chosenText = ref("");

const submitInActive = computed(() => {
  let _submitInActive = false;
  selectedOptions.value.forEach((group) => {
    if (group.length == 0) {
      _submitInActive = true;
    }
  });
  return _submitInActive;
});

onBeforeMount(() => {
  eventBus.on("diag_choice_node", (data) => {
    handleData(data);
    handleChoice(data);
  });
});

onMounted(() => {
  const query = { ...route.query };
  roleName = query.roleName;
  eventBus.on("countdown-over", () => {
    diagList.value.push("未回答");
    props.ws.send(
      JSON.stringify({
        type: "option_selected",
        action_state: "-",
      })
    );
  });
});

onUnmounted(() => {
  eventBus.offAll();
});

const checkDistance = () => {
  const container = document.querySelector(".up-slide-container");
  nextTick(() => {
    container.scrollTo({
      top: container.scrollHeight,
      behavior: "smooth",
    });
  });
}; // 监听items变化

watch(
  () => diagList,
  () => {
    checkDistance();
  },
  { deep: true }
);

const handleData = (data) => {
  scene = data;
  selectedOptions.value = [];
  choiceGroups = [];
  nodeType.value = data.node_type;
  content.value.texts = structuredClone(data.texts);
  content.value.textsTypewriter = data.textsTypewriter;
  diagList.value.push(...data.texts);
  content.value.imgs = data.imgs;
  content.value.title = data.title;
  content.value.chapter = data.chapter;
};

const chooseDiag = (data) => {
  chosenText.value = data;
};

const handleChoice = (data) => {
  if (data.choice_groups.length > 0) {
    choiceGroups = data.choice_groups;
    for (let i = 0; i < data.choice_groups.length; i++) {
      if (data.choice_groups[i].choices_type == "multi") {
        selectedOptions.value.push([]);
      } else {
        selectedOptions.value.push("");
      }
    }
  } else if (data.choices.length > 0) {
    choiceGroups.push({
      choice_limit: data.choice_limit || data.choices.length,
      choices_type: data.choice_type,
      choices: shuffle(data.choices),
    });
    if (data.choice_type == "multi") {
      selectedOptions.value.push([]);
    } else {
      selectedOptions.value.push("");
    }
  }
};

const handleSubmit = async (event) => {
  const selectedStates = [];
  selectedOptions.value.forEach((item) => {
    if (Array.isArray(item)) {
      item.forEach((option) => {
        selectedStates.push(option);
      });
    } else {
      selectedStates.push(item);
    }
  });
  selectedOptions.value = [];
  let submittedStates = selectedStates.join(",");
  if (submittedStates.length == 0) {
    submittedStates = "*";
  }
  if (nodeType.value == "role_choice_node") {
    const roleMap = {
      0: "red_side",
      1: "blue_side",
      2: "neutral_side",
    };
    roleName = roleMap[submittedStates];
    const query = { ...route.query };
    query["roleName"] = roleName;
    router.replace({ query });
  }
  diagList.value.push(chosenText.value);
  chosenText.value = "";
  setTimeout(() => {
    eventBus.emit("submitState", {
      scene,
      submittedStates,
    });
  }, 800);
};
</script>
<style lang="scss" scoped>
.bg-container {
  flex: 2;
  margin-top: 10px;
  border-radius: 8px;
  padding: 10px 10px;

  .material {
    background: #fff;
    line-height: normal;
    font-size: 14px;
    margin-bottom: 10px;
    border-radius: 10px;
    outline: 1px solid black;
    height: 340px;

    .scene_title {
      text-align: center;
      font-size: 18px;
      font-weight: bold;
    }

    .diag-container {
      padding: 4px 8px;

      .title {
        font-size: 16px;
        font-weight: bold;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 10px;
      }

      .up-slide-container {
        overflow-y: scroll;
        pointer-events: none;

        &::-webkit-scrollbar {
          display: none;
        }

        height: 300px;
        padding-bottom: 10px;

        .diag-item {
          margin-top: 20px;
          width: 100%;
          display: flex;
          align-items: center;

          .icon {
            width: 40px;
            height: 40px;
            background: #bcbcbc;
            border-radius: 10px;
            position: relative;

            .role {
              font-size: 12px;
              position: absolute;
              top: -18px;
              left: 50%;
              transform: translateX(-50%);
              width: 100%;
              display: flex;
              justify-content: center;
            }

            img {
              width: 100%;
              height: 100%;
              border-radius: 10px;
            }
          }

          .diag-left {
            width: 63%;
            outline: 1px solid black;
            position: relative;
            /* background: #edeef0; */
            background: #fff;
            min-height: 50px;
            border-radius: 5px;
            padding: 5px;
          }

          .diag-left::after {
            content: "";
            position: absolute;
            top: 6px;
            left: -11px;
            width: 0;
            height: 0;
            border-top: 11px solid transparent;
            border-bottom: 11px solid transparent;
            border-right: 11px solid black;
          }

          .diag-left::before {
            content: "";
            position: absolute;
            top: 7px;
            left: -9.5px;
            width: 0;
            height: 0;
            border-top: 10px solid transparent;
            border-bottom: 10px solid transparent;
            border-right: 10px solid #edeef0;
            z-index: 1;
          }

          .diag-right {
            width: 63%;
            outline: 1px solid black;
            position: relative;
            background: #aae97b;
            min-height: 50px;
            border-radius: 5px;
            padding: 5px;
          }

          .diag-right::after {
            content: "";
            position: absolute;
            top: 6px;
            right: -11px;
            width: 0;
            height: 0;
            border-top: 11px solid transparent;
            border-bottom: 11px solid transparent;
            border-left: 11px solid black;
          }

          .diag-right::before {
            content: "";
            position: absolute;
            top: 7px;
            right: -9.5px;
            width: 0;
            height: 0;
            border-top: 10px solid transparent;
            border-bottom: 10px solid transparent;
            border-left: 10px solid #aae97b;
            z-index: 1;
          }
        }

        .item-left {
          .icon {
            margin-right: 16px;
          }
        }

        .item-right {
          flex-direction: row-reverse;

          .icon {
            margin-left: 16px;
          }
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
        /* flex-direction: column; */
        align-items: center;
        justify-content: space-between;

        :deep(.el-radio-button__inner) {
          width: 160px !important;
          height: 120px;
          background: #c3ddf4 !important;
          color: oklch(0.551 0.027 264.364);
          text-align: left;
          border-radius: 10px !important;
          display: flex;
          align-items: center;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: normal;
          line-height: normal;
          padding: 10px;
        }

        :deep(.el-radio-button.is-active .el-radio-button__inner) {
          background-color: #409EFF!important;
          color: #fff!important;
          border-color: #409EFF!important;
        }

        .choice-item {
          margin-top: 4px;
        }
      }

      :deep(.el-checkbox__input) {
        margin-top: 3px;
      }
    }
  }
}
</style>
