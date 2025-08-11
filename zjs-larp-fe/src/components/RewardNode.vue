<template>
  <div class="bg-container">
    <div class="w-full px-0 flex items-center">
      <div v-for="(item, index) in scenes" class="h-2 mr-0.5 flex-1/4"
        :class="[index + 1 >= activeIndex.sceneIndex ? 'bg-gray-300' : '', index + 1 < activeIndex.sceneIndex ? roleMap[roleName]['bgClass'] : '']">
        <div v-if="index + 1 == activeIndex.sceneIndex" class="h-full bg-[#c3ddf4]"
          :class="[{ 'w-1/3': activeIndex.eventIndex === 1, 'w-2/3': activeIndex.eventIndex === 2, 'w-3/3': activeIndex.eventIndex === 3 }, roleMap[roleName]['bgClass']]">
        </div>
      </div>
    </div>

    <div class="content-container" v-if="nodeType == 'reward'">
      <div class="typewriter-container text-gray-700 leading-4.5"
        :class="{ 'bg-[#c3ddf4]': roleName == 'blue_side', 'bg-[#ffded6]': roleName == 'red_side', 'bg-[#ead9fb]': roleName == 'neutral_side' }">
        <div class="title-container" v-typewriter="{ active: content.textsTypewriter, html: content.title }"></div>
      </div>
      <div class="reward-container"
        :class="{ 'bg-blue-50': roleName == 'blue_side', 'bg-red-50': roleName == 'red_side', 'bg-purple-50': roleName == 'neutral_side' }">
        <!-- <div class="reward-title">本轮效果评估</div> -->
        <div class="reward-item" v-for="(item, index) in reward_dimension">
          <div class="title">{{ item }}:</div>
          <div class="progress-container bg-gray-200">
            <div class="progress-bar" :style="{
              width: Math.min(content.reward[item] + 10, 100) + '%',
              background: reward_dimension_color[item],
            }">
              <div class="progress-text text-white">{{ content.reward[item] }}</div>
            </div>
            <!-- <div class="progress-full-text">100</div> -->
          </div>
        </div>
      </div>
      <div class="role-container">
        <!-- 三角色头像&附属内容 -->
        <div v-for="(item, key) in roleMap">
          <div :class="key">
            <div class="avatar rounded-full flex items-center justify-center mr-20 animate__animated"
              :class="[roleMap[key]['avatarClass'], { 'animate__headShake': shakeIcon == key }]">
              <span class="text-sm" :class="roleMap[key]['textClass']">{{ roleMap[key]['avatarName'] }}</span>
            </div>
            <div class="policy-container">
              <div class="policy-item" v-for="(item, index) in content.policy[key]['cards']" :key="index">
                {{ item }}
              </div>
            </div>
          </div>
        </div>
        <!-- 策略汇总 -->
        <transition name="fade" v-show="![PlayPhase.FadeInMyTurn, PlayPhase.MyTurn, PlayPhase.FadeOutMyTurn].includes(shakeIcon as PlayPhase)">
          <div class="policy-summary">
            <!-- <div class="policy-title">策略汇总</div> -->
            <div v-for="(item, key) in roleMap">
              <div class="policy-text animate__animated flex-col py-1"
                :class="['text-' + key, { 'animate__slideInLeft': shakeIcon == key && key == 'red_side', 'animate__slideInRight': shakeIcon == key && key == 'blue_side', 'animate__slideInUp': shakeIcon == key && key == 'neutral_side' }]"
                :style="{ visibility: content.policy[key]['choices'].length ? 'visible' : 'hidden' }">
                <div class="text-center w-full text-gray-800 mb-1">{{ roleMap[key]["name"] }}所选策略：</div>
                <div v-for="(choiceItem, index) in content.policy[key]['choices']" class="w-full mb-1 text-gray-900 flex items-center justify-between">
                  <div class="whitespace-nowrap flex-1/4">【{{ content.policy[key]['cards'][index] }}】</div>
                  <div class="flex-grow flex-3/4">{{ choiceItem }}</div>
                </div>

              </div>
            </div>
          </div>
        </transition>
        <!-- 当前页面角色目标 -->
        <transition name="fade" v-show="shakeIcon == PlayPhase.MyTurn && roleName != 'neutral_side'">
          <div class="text-gray-700 text-sm">
            策略四选二
          </div>
        </transition>
        <transition name="fade" v-show="shakeIcon == PlayPhase.MyTurn && roleName == 'neutral_side'">
          <div class="text-gray-700 text-sm">
            策略三选一
          </div>
        </transition>
        <transition name="fade" v-show="shakeIcon == PlayPhase.MyTurn">
          <div :class="roleName + '-goal'" class="goal-container">
            {{ roleMap[roleName]["name"] }}目标：{{ content.policy[roleName]["goal"] }}
          </div>
        </transition>

        <!-- 策略选择 -->
        <transition name="fade" v-show="shakeIcon == PlayPhase.MyTurn">
          <div class="policy-choice-container">
            <div v-for="(group, index) in choiceGroups" class="options" :key="index">
              <!-- 多选 -->
              <el-checkbox-group v-if="group.choices_type == 'multi'" v-model="selectedOptions[index]"
                class="checkbox-group" :max="group.choice_limit">
                <el-checkbox-button v-for="(option, index) in group.choices" :key="index" :label="option.btn"
                  :value="option.state" class="choice-item" :class="roleName + '-choice'" />
              </el-checkbox-group>
            </div>
          </div>
        </transition>
      </div>
    </div>

    <div class="summary-container" v-else-if="nodeType == 'summary'">
      <div class="title-container" v-html="content.title"></div>
      <div class="score">
        <div class="score-detail">本章得分{{ content.choiceReward }}/100</div>
      </div>
      <div class="typewriter-container">
        <div class="summary-text" v-typewriter="{ active: content.textsTypewriter, html: content.texts }"></div>
      </div>
    </div>

    <div class="interaction-area">
      <!-- <el-button @click="handleSubmit" type="primary" class="submit"> 继续 </el-button> -->
      <larp-button class="submit" :btnClick="handleSubmit" :disabled="submitInActive">
        {{ submitBtnText }}
      </larp-button>
    </div>
  </div>
</template>
<script setup lang="ts">
import { onUnmounted, onBeforeMount, ref } from "vue";
import { computed } from "vue";
import { useRoute } from "vue-router";
import LarpButton from "@/components/UI-widget/LarpButton.vue";
import { shuffle } from "lodash-es";
import EventBus from "@/utils/bus.ts";
import { Play } from "lucide-vue-next";

enum PlayPhase {
  BeforeMyTurn = "BeforeMyTurn",
  FadeInMyTurn = "FadeInMyTurn",
  MyTurn = "MyTurn",
  FadeOutMyTurn = "FadeOutMyTurn",
  Done = "Done",
  Red = "red_side",
  Blue = "blue_side",
  Neutral = "neutral_side",
  Empty = "",
}

const eventBus = new EventBus();
const route = useRoute();
const submitInActive = computed(() => {
  let _submitInActive = true;
  if (content.value.nodeName.includes("总结") || [PlayPhase.BeforeMyTurn, PlayPhase.Done].includes(shakeIcon.value)) {
    _submitInActive = false;
  }
  if (
    shakeIcon.value == PlayPhase.MyTurn &&
    selectedOptions.value.length > 0 &&
    selectedOptions.value[0].length > 0
  ) {
    _submitInActive = false;
  }
  return _submitInActive;
});
const submitBtnText = computed(() => {
  let _submitBtnText = "确定";
  if (
    content.value.nodeName.includes("总结") ||
    content.value.nodeName.includes("小结") ||
    shakeIcon.value == PlayPhase.BeforeMyTurn
  ) {
    _submitBtnText = "继续";
  }
  return _submitBtnText;
});
const content = ref({
  nodeName: "",
  imgs: [],
  texts: [],
  textsTypewriter: false,
  title: "",
  chapter: "",
  reward: {},
  choiceReward: null,
  policy: {
    red_side: {
      goal: "",
      cards: [],
      choices: [],
    },
    blue_side: {
      goal: "",
      choices: [],
    },
    neutral_side: {
      goal: "",
      choices: [],
    },
  },
});
let scene;
const scenes = [
  { title: "场景一", events: ["事件1", "事件2", "事件3"] },
  { title: "场景二", events: ["事件1", "事件2", "事件3"] },
  { title: "场景三", events: ["事件1", "事件2", "事件3"] },
  { title: "场景四", events: ["事件1", "事件2", "事件3"] },
];
const reward_dimension = [
  "舆情影响力",
  "政府公信力",
  "社会关切度",
  // "议题热度",
  // "策略风险",
];
let roleName: any = "";
let choiceGroups = [];
const selectedOptions = ref([]);
let shakeIcon = ref<PlayPhase>()
const roleMap = {
  red_side: {
    avatarName: "红",
    name: "红方",
    avatarClass: "bg-red-100",
    textClass: "text-red-600",
    bgClass: "bg-[#ffded6]",
  },
  blue_side: {
    avatarName: "蓝",
    name: "蓝方",
    avatarClass: "bg-blue-100",
    textClass: "text-blue-600",
    bgClass: "bg-[#c3ddf4]",
  },
  neutral_side: {
    avatarName: "中",
    name: "中立方",
    avatarClass: "bg-blue-100",
    textClass: "text-purple-600",
    bgClass: "bg-[#ead9fb]",
  },
};
const reward_dimension_color = {
  舆情影响力: "#EF4444",
  政府公信力: "#3B82F6",
  社会关切度: "#8B5CF6",
  // "议题热度": "#61E054",
  // "策略风险": "#6BA8FF",
};
const activeIndex = computed(() => {
  let eventIndex = 0;
  let sceneIndex = 0;
  if (content.value.nodeName == "4章总结") {
    eventIndex = 3;
    sceneIndex = 3;
  }
  const regexScene = new RegExp(`场景(\\d+)`);
  const sceneMatch = content.value.nodeName.match(regexScene);
  if (sceneMatch) {
    sceneIndex = Number(sceneMatch[1]);
  } else if (content.value.nodeName.indexOf("章总结") != -1) {
    sceneIndex = 4;
  } else {
    sceneIndex = 1;
  }
  const regexEvent = new RegExp(`节点(\\d+)`);
  const eventMatch = content.value.nodeName.match(regexEvent);
  if (eventMatch) {
    // 场景1节点1
    eventIndex = Number(eventMatch[1]);
  } else if (
    content.value.nodeName.indexOf("小结") != -1 ||
    content.value.nodeName.indexOf("总结") != -1
  ) {
    // 场景1小结 or 场景1总结
    eventIndex = 3;
  } else {
    // 场景1
    eventIndex = 1;
  }
  // return (sceneIndex - 1) * 3 + eventIndex - 1;
  return {
    eventIndex,
    sceneIndex,
  }
  // return 0
});
const nodeType = computed(() => {
  const reward = /^场景\d节点\d/;
  const summary = /总结/;
  const scene = /^场景\d$/;
  if (scene.test(content.value.nodeName)) {
    return "scene";
  } else if (summary.test(content.value.nodeName)) {
    return "summary";
  } else {
    return "reward";
  }
});

onBeforeMount(() => {
  const query = { ...route.query };
  roleName = query.roleName;
  eventBus.on("reward_node", async (data) => {
    handleData(data);
  });
});

onUnmounted(() => {
  eventBus.offAll();
});

const handleData = async (data) => {
  content.value.nodeName = data.node_name;
  content.value.title = data.title;
  content.value.choiceReward = data.attachment.reward;
  scene = data;
  if (content.value.nodeName.includes("小结")) {
    shakeIcon.value = PlayPhase.Done;
    content.value.reward = data.attachment.reward;
    content.value.policy = data.attachment.policy;
  } else if (content.value.nodeName.includes("总结")) {
    shakeIcon.value = PlayPhase.Done;
    content.value.texts = data.texts;
    content.value.textsTypewriter = data.texts_typewriter;
    content.value.chapter = data.chapter;
    content.value.imgs = data.imgs;
    content.value.reward = data.attachment.reward;
  } else {
    shakeIcon.value = PlayPhase.Empty;
    content.value.title = data.title;
    content.value.texts = data.texts;
    content.value.textsTypewriter = data.texts_typewriter;
    content.value.chapter = data.chapter;
    content.value.imgs = data.imgs;
    content.value.reward = data.attachment.reward;
    for (let role of ["red_side", "blue_side", "neutral_side"]) {
      content.value.policy[role].goal = data.attachment.policy[role].goal;
      content.value.policy[role].choices = [];
      content.value.policy[role].cards = [];
    }

    if (data.choices.length > 0) {
      selectedOptions.value = [];
      choiceGroups = [];
      data.choices = shuffle(data.choices);
      choiceGroups.push({
        choice_limit: data.choice_limit || data.choices.length,
        choices_type: data.choice_type,
        choices: data.choices,
      });
      selectedOptions.value.push([]);
    }

    Object.keys(content.value.reward).forEach((key, item) => {
      content.value.reward[key] = Math.max(0, content.value.reward[key]);
    });

    //会被反复调用，mitt没有once，需要手动取消
    eventBus.on("typewriter-finished", (msg) => {
      handlePolicy(data.attachment.policy);
      eventBus.off("typewriter-finished");
    });
  }
};

const handlePolicy = async (policy) => {
  let submittedStates = "";
  // for (let role of ["red_side", "blue_side", "neutral_side"]) {
  for (let role of [PlayPhase.Red, PlayPhase.Blue, PlayPhase.Neutral]) {
    let delayTime = 1500 + Math.sign(Math.random() - 0.5) * 300;
    if (role == roleName) {
      submittedStates = await waitPolicyChoice(role);
    }
    await delay(delayTime, () => {
      content.value.policy[role].choices = policy[role].choices;
      content.value.policy[role].cards = policy[role].cards;
      shakeIcon.value = role;
    });
  }
  await delay(50, () => {
    eventBus.emit("submitState", {
      scene,
      submittedStates,
    });
  });
};

const waitPolicyChoice = (role): Promise<string> => {
  return new Promise(async (resolve, reject) => {
    let chosen_policy = [];
    let chosen_cards = [];
    shakeIcon.value = PlayPhase.BeforeMyTurn
    if (role == 'red_side') {
      shakeIcon.value = PlayPhase.FadeInMyTurn
      await delay(600, () => { });
      shakeIcon.value = PlayPhase.MyTurn
      eventBus.emit('start-countdown', null)
    }
    eventBus.on(PlayPhase.FadeInMyTurn, async () => {
      shakeIcon.value = PlayPhase.FadeInMyTurn
      await delay(600, () => { });
      shakeIcon.value = PlayPhase.MyTurn
      eventBus.emit('start-countdown', null)
    })
    eventBus.on("policy-selected", async (submittedStates: string) => {
      const chosenStates = submittedStates.split(",");
      chosen_policy = choiceGroups[0].choices
        .filter((item) => chosenStates.includes(item.state.toString()))
        .map((item) => {
          return item.btn.split("：")[1];
        });
      chosen_cards = choiceGroups[0].choices
        .filter((item) => chosenStates.includes(item.state.toString()))
        .map((item) => {
          return item.btn.split("：")[0].replace('【', '').replace('】', '');
        });
      // 注意：所有因为选择完成而触发的事件，都需要手动取消监听
      eventBus.off("policy-selected");
      eventBus.off("countdown-over");
      eventBus.off(PlayPhase.MyTurn);
      eventBus.emit("stop-countdown", null);
      scene.attachment.policy[role].choices = chosen_policy; //当前选择
      scene.attachment.policy[role].cards = chosen_cards;
      shakeIcon.value = PlayPhase.FadeOutMyTurn;
      await delay(600, () => { });
      resolve(submittedStates);
    });
    eventBus.on("countdown-over", () => {
      // 注意：所有因为选择完成而触发的事件，都需要手动取消监听
      eventBus.off("policy-selected");
      eventBus.off("countdown-over");
      resolve("-");
    });
  });
};

const delay = (ms, callback: Function) => {
  return new Promise((resolve) => {
    const res = callback();
    setTimeout(() => {
      resolve(res);
    }, ms)
  }
  );
};

const handleSubmit = async (event) => {
  if (shakeIcon.value == PlayPhase.Done || content.value.nodeName.includes("总结")) {
    eventBus.emit("submitState", {
      scene,
      submittedStates: "*",
    });
    return;
  } else if (shakeIcon.value == PlayPhase.BeforeMyTurn) {
    eventBus.emit(PlayPhase.FadeInMyTurn, null);
  } else if (shakeIcon.value == PlayPhase.MyTurn) {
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
    let submittedStates = selectedStates.join(",");
    eventBus.emit("policy-selected", submittedStates);
  }
};
</script>
<style scoped>
.bg-container {
  flex: 2;
  margin-top: 10px;
  background: #fff;
  border-radius: 8px;
  padding: 6px 10px !important;

  .scene_title {
    text-align: center;
    font-size: 18px;
    font-weight: bold;
  }

  .event-progress {
    position: relative;

    .progress-line {
      position: absolute;
      top: 0px;
      left: 0;
      right: 0;
      height: 4px;
      background-color: #e5e7eb;
      z-index: 0;
    }

    .progress-line-completed {
      position: absolute;
      top: 0px;
      left: 0;
      height: 4px;
      background: linear-gradient(90deg, #10b981 0%, #3b82f6 100%);
      z-index: 1;
      transition: width 0.5s ease;
    }

    .scene-node {
      /* margin-top: 10px; */
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background-color: #e5e7eb;
      border: 2px solid #fff;
      box-shadow: 0 0 0 2px #e5e7eb;
      z-index: 2;
      transition: all 0.3s ease;
    }

    .scene-node.completed {
      background-color: #10b981;
      box-shadow: 0 0 0 2px #10b981;
    }

    .scene-node.active {
      background-color: #3b82f6;
      box-shadow: 0 0 0 2px #3b82f6;
      transform: scale(1.2);
    }

    .event-node {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background-color: #e5e7eb;
      border: 2px solid #fff;
      box-shadow: 0 0 0 1px #e5e7eb;
      z-index: 2;
      transition: all 0.3s ease;
    }

    .event-node.completed {
      background-color: #10b981;
      box-shadow: 0 0 0 1px #10b981;
    }

    .event-node.active {
      background-color: #3b82f6;
      box-shadow: 0 0 0 1px #3b82f6;
      transform: scale(1.2);
    }
  }

  .content-container {
    .typewriter-container {
      margin-top: 4px;
      border-radius: 10px;
      padding: 4px 4px;
      /* outline: 1px black solid; */
      /* background: #fff; */

      .section-desc {
        text-align: center;
        font-size: 14px;
        font-weight: bold;
      }

      .title-container {
        margin-top: 4px;
        padding: 0 4px;
        font-size: 11.5px;
        min-height: 64px;
      }
    }

    .reward-container {
      margin: 10px auto;
      border-radius: 10px;
      padding: 4px 4px;
      /* outline: 1px black solid; */
      /* background: #fff; */
      font-size: 12px;
      display: flex;
      outline: 1px solid #edeef0;

      .reward-title {
        text-align: center;
      }

      .reward-item {
        flex: 1;
        flex-shrink: 0;
        padding: 0 10px;
        display: flex;
        flex-direction: column;
        align-items: center;
        height: 40px;

        .title {
          height: 100%;
          line-height: 20px;
        }

        .progress-container {
          position: relative;
          height: 24px;
          width: 100%;
          border-radius: 24px;
          /* outline: 1px black solid; */

          .progress-text {
            position: absolute;
            height: 100%;
            line-height: 140%;
            font-size: 11px;
            left: 50%;
            top: 50%;
            transform: translate(-50%, -50%);
            z-index: 1;
          }

          .progress-bar {
            position: absolute;
            height: 100%;
            border-radius: 20px;
            /* outline: 1px solid; */
          }
        }
      }
    }

    .role-container {
      position: relative;
      margin-top: 6px;
      border-radius: 10px;
      padding: 10px 4px;
      /* outline: 1px black solid; */
      background: #edeef0;
      min-height: 280px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-start;

      .red_side {
        position: absolute;
        left: 6px;
        top: 6px;
        width: 34px;

        .avatar {
          &::after {
            background: #EF4444;
          }
        }

        .policy-container {
          position: absolute;
          height: 34px;
          top: 0px;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          left: calc(100% + 6px);

          .policy-item {
            background: #ffded6;
          }
        }
      }

      .blue_side {
        position: absolute;
        right: 6px;
        top: 6px;
        width: 34px;

        .avatar {
          &::after {
            background: #3B82F6;
          }
        }

        .policy-container {
          position: absolute;
          height: 34px;
          top: 0px;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          right: calc(100% + 6px);

          .policy-item {
            background: #c3ddf4;
          }
        }
      }

      .neutral_side {
        position: absolute;
        left: 50%;
        bottom: 6px;
        transform: translateX(-50%);
        width: 36px;
        align-items: center;
        justify-content: center;

        .avatar {
          &::after {
            background: #8B5CF6;
          }
        }

        .policy-container {
          position: absolute;
          left: calc(100% + 6px);
          bottom: 0;
          display: flex;
          flex-direction: column;
          justify-content: center;
          height: 34px;

          .policy-item {
            background: #ead9fb;
          }
        }
      }

      .avatar {
        width: 36px;
        height: 36px;

        .avatar-text {
          margin-top: 4px;
          text-align: center;
          font-size: 10px;
          width: 34px;
        }

        &::after {
          content: '';
          position: absolute;
          bottom: 0;
          right: 0;
          width: 12px;
          height: 12px;
          border-radius: 50%;
          /* background-color: red; */
          border: 2px solid white;
        }
      }

      .policy-container {
        padding-top: 6px;

        .policy-item {
          min-width: 50px;
          /**不得换行 */
          white-space: nowrap;
          font-size: 10px;
          border-radius: 8px;
          height: 16px;
          display: flex;
          justify-content: center;
          align-items: center;
          margin-bottom: 4px;
          /* outline: 1px black solid; */
          outline: 1px #cdcdcd solid;
        }
      }

      .goal-container {
        margin-top: 14px;
        width: calc(100% - 80px);
        padding: 6px;
        font-size: 12px;
        border-radius: 10px;

        &.red_side-goal {
          background: #ffded6;
        }

        &.blue_side-goal {
          background: #c3ddf4;
        }

        &.neutral_side-goal {
          background: #ead9fb;
        }
      }

      .policy-summary {
        margin: 40px auto;
        width: calc(100% - 20px);
        border-radius: 10px;
        padding: 6px 4px 0 4px;
        display: flex;
        flex-direction: column;
        justify-content: start;
        /* align-items: center; 如果设置水平居中，会导致无法自动占满宽度 */
        min-height: 200px;
        background: #fff;

        .policy-title {
          font-size: 14px;
          text-align: center;
        }

        .policy-text {
          flex: 1;
          min-height: 50px;
          margin-bottom: 6px;
          font-size: 12px;
          display: flex;
          justify-content: center;
          align-items: flex-start;
          border-radius: 5px;

          &.text-red_side {
            background: #ffded6;
          }

          &.text-blue_side {
            background: #c3ddf4;
          }

          &.text-neutral_side {
            background: #ead9fb;
          }
        }
      }

      .policy-choice-container {
        margin-top: 4px;
        margin-bottom: 44px;
        width: calc(100% - 20px);
        background: #fff;
        padding: 4px 6px;
        border-radius: 10px;
        display: flex;
        flex-direction: column;

        .checkbox-group {
          width: 100%;
          display: flex;
          flex-direction: column;
          align-items: flex-start;
          justify-content: flex-start;

          /**选择按钮 */
          :deep(.el-checkbox-button__inner) {
            width: 73vw !important;
            background: #4499da !important;
            color: #333;
            text-align: left;
            border-radius: 10px !important;
            display: block;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: normal;
            line-height: normal;
            padding: 4px 2px;
            font-size: 12px;
          }

          /**最后那个选择方框 */
          :deep(.el-checkbox-button__original) {
            z-index: 1;
            opacity: 1 !important;
            width: 10px !important;
            height: 10px !important;
            right: -10px !important;
            bottom: 50% !important;
            transform: translate(50%, 50%) !important;
          }

          :deep(.el-checkbox-button__original)::after {
            /* 添加你想要的伪元素样式 */
            /* content: "选择"; */
            display: block;
            width: 30px;
            height: 10px;
            line-height: 10px;
            font-size: 10px;
            color: black;
            margin-left: 14px;
          }

          .choice-item {
            margin-top: 4px;
          }

          .red_side-choice :deep(.el-checkbox-button__inner) {
            background: #ffded6 !important;
          }

          .blue_side-choice :deep(.el-checkbox-button__inner) {
            background: #c3ddf4 !important;
          }

          .neutral_side-choice :deep(.el-checkbox-button__inner) {
            background: #ead9fb !important;
          }
        }
      }
    }
  }

  .summary-container {
    .title-container {
      margin-top: 20px;
      font-weight: bold;
      font-size: 18px;
      text-align: center;
    }

    .score {
      display: flex;
      justify-content: center;
      align-items: center;

      .score-detail {
        margin: 4px auto;
        font-size: 18px;
        font-weight: bold;
      }
    }

    .summary-text {
      margin-top: 20px;
      margin-bottom: 120px;
      padding: 20px 10px;
      border-radius: 20px;
      border: 1px black solid;
      font-size: 14px;
      line-height: normal;
    }
  }

  .scene-container {
    .title-container {
      margin-top: 10px;
      font-weight: bold;
      font-size: 14px;
    }

    .reward-container {
      margin-top: 10px;
      border-radius: 20px;
      padding: 10px 4px;
      border-width: 1px;
      border-style: solid;
      background: #fff;
      font-size: 14px;

      .reward-title {
        margin-bottom: 6px;
      }

      .reward-item {
        display: flex;
        margin-bottom: 6px;
        align-items: center;
        height: 20px;

        .title {
          width: 120px;
          height: 20px;
          line-height: 20px;
        }

        .progress-container {
          background: #e4fbe5;
          height: 20px;
          width: 100%;
          border-radius: 20px;
          border-width: 1px;
          border-style: solid;
          position: relative;

          .progress-text {
            position: absolute;
            line-height: 20px;
            left: 10px;
            z-index: 1;
          }

          .progress-bar {
            height: 18px;
            height: 100%;
            border-radius: 20px;
            outline: 1px solid black;
          }

          .progress-full-text {
            position: absolute;
            top: 0;
            line-height: 20px;
            right: 10px;
            z-index: 1;
          }
        }
      }
    }

    .scene-text-container {
      margin-top: 10px;

      .scene-text {
        font-size: 20px;
        font-weight: bold;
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
  }
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
