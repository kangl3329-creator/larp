<template>
  <div class="game-room">
    <div class="timer" v-if="countDownBlackList.indexOf(nodeName) == -1">
      倒计时：<span class="timer-bold">{{ countdownSecond }}</span> 秒
    </div>
    <div
      class="chapter"
      v-html="content.chapter"
      v-if="content.chapter"
      @click="popBackground"
    ></div>

    <choice-node :ws="ws" v-if="message_map[nodeType] == 'choice_node'" />
    <role-choice-node :ws="ws" v-if="message_map[nodeType] == 'role_choice_node'" />
    <chapter-choice-node :ws="ws" v-if="message_map[nodeType] == 'chapter_choice_node'" />
    <reward-node :wsData="wsData" :ws="ws" v-if="nodeType == 'reward_node'" />
    <background-node
      :wsData="wsData"
      :ws="ws"
      v-if="message_map[nodeType] == 'background_node'"
    />
    <completed-summary-node
      :wsData="wsData"
      :ws="ws"
      v-if="message_map[nodeType] == 'completed_summary_node'"
    />
    <summary-node
      :wsData="wsData"
      :ws="ws"
      v-if="message_map[nodeType] == 'summary_node'"
    />
    <dialogue-choice-node
      :wsData="wsData"
      :ws="ws"
      v-if="message_map[nodeType] == 'diag_choice_node'"
    />
    <final-summary-node
      :wsData="wsData"
      :ws="ws"
      v-if="message_map[nodeType] == 'final_summary_node'"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { Howl, Howler } from "howler";
import moment from "moment";
import { ElMessageBox } from "element-plus";
import { useStore } from "vuex";

import ChoiceNode from "@/components/ChoiceNode.vue";
import RoleChoiceNode from "@/components/RoleChoiceNode.vue";
import ChapterChoiceNode from "@/components/ChapterChoiceNode.vue";
import RewardNode from "@/components/RewardNode.vue";
import BackgroundNode from "@/components/BackgroundNode.vue";
import SummaryNode from "@/components/SummaryNode.vue";
import DialogueChoiceNode from "@/components/DialogueChoiceNode.vue";
import FinalSummaryNode from "@/components/FinalSummaryNode.vue";
import CompletedSummaryNode from "@/components/CompletedSummaryNode.vue";
import config from "@/config/config.ts";
import { createGameRequest } from "@/api/game.ts";
import EventBus from "@/utils/bus.ts";
import { loadResource } from "@/utils/loadSource.ts";

const eventBus = new EventBus();
const route = useRoute();
const router = useRouter();
const store = useStore();
let dubPlayer = null;
let soundInit = false;
let bgPlayer = null;
let pingPongTimer = null;
let wsShouldClose = false;

interface StateMessage {
  roleName: string;
  type: "other-player" | "yourself";
  stateName: string;
}

const wsData = ref({});
const message_map = {
  background_node: "background_node",
  preface_node: "background_node",
  choice_node: "choice_node",
  role_choice_node: "role_choice_node",
  chapter_choice_node: "chapter_choice_node",
  summary_node: "summary_node",
  completed_summary_node: "completed_summary_node",
  final_summary_node: "final_summary_node",
  reward_node: "reward_node",
  diag_choice_node: "diag_choice_node",
  empty: "empty",
};

const content = ref({
  imgs: [],
  texts: [],
  textsTypewriter: false,
  title: "",
  chapter: "",
  reward: {},
});

const actionList = ref<StateMessage[]>([]);

let ws: WebSocket;
let roleName: any = "";
let gameId: any = "";
let userId: any = "";
let youTurnInActive = ref(true);
let nodeType = ref("");
let nodeName = ref("start");
const COUNTDOWN_30 = 30;
const COUNTDOWN_60 = 60;
let countdownSecond = ref(30);
let countdownTimer: any = null;

const countDownBlackList = ref([
  "start",
  "沥心沙案例介绍",
  "演练流程",
  "1章背景",
  "1章总结",
  "2章背景",
  "2章总结",
  "3章背景",
  "3章总结",
  "4章背景",
  "演练操作说明",
  "背景介绍",
  "4章总结",
  "5章背景",
  "5章总结",
  "角色选择",
  "尚未完成",
  "6章总结",
]);

const createGame = async () => {
  const query = { ...route.query };
  userId = route.query["userId"];
  if (query["game_id"]) {
    gameId = query["game_id"];
    roleName = query["roleName"];
    return;
  }
  const response = await createGameRequest();
  gameId = response["game_id"];
  roleName = "gov_staff";
  query["game_id"] = gameId;
  query["roleName"] = roleName;
  await router.replace({ query });
};

const initWebSocket = () => {
  const baseUrl = config.wsBaseUrl;
  ws = new WebSocket(
    `${baseUrl}/game_communicate?game_id=${gameId}&user_id=${userId}&role_name=${roleName}&token=${route.query.token}`
  );
  ws.onmessage = async (event) => {
    let data = JSON.parse(event.data);
    switch (data.msg_type) {
      case "join":
        handleJoin(data.msg);
        break;
      case "scene":
        await handleScene(data);
        break;
      case "state":
        handleState(data);
        break;
      case "pong":
        handlePingPong();
        break;
      default:
        break;
    }
  };

  ws.onerror = (error) => {
    // Amessage.error("连接发生错误");
    console.log(error);
    // reconnect();
  };

  ws.onclose = (msg) => {
    console.log(msg.code, msg.code == 4001);
    if (msg.code == 4001) {
      router.replace({ name: "invalid" });
    }
    // reconnect();
  };
};

const reconnect = () => {
  if (wsShouldClose) {
    return;
  }
  initWebSocket();
};

const handleJoin = (msg) => {
  // Amessage.info(msg)
};

const handleScene = async (data) => {
  // 跳转新场景，先清倒计时
  clearInterval(countdownTimer);
  nodeType.value = data.node_type;
  nodeName.value = data.node_name;
  if (nodeType.value == "reward_node") {
    countdownSecond.value = COUNTDOWN_60;
  } else {
    countdownSecond.value = COUNTDOWN_30;
  }
  await playDub(data);
  wsData.value = data;
  
  if (nodeType.value == "end") {
    router.replace({ name: "enterGame", query: { token: route.query.token } });
  }
  content.value.chapter = data.chapter;
  content.value.texts = data.texts;
  content.value.textsTypewriter = data.textsTypewriter;
  for (let index = 0; index < data.imgs.length; index++) {
    const img = data.imgs[index];
    data.imgs[index] = await loadResource(img, "img");
  }
  setTimeout(() => {
    eventBus.emit(message_map[nodeType.value], data);
  }, 0);
  if (
    countDownBlackList.value.indexOf(nodeName.value) == -1 &&
    nodeType.value != "reward_node" &&
    !content.value.textsTypewriter
  ) {
    startCountDown();
  }
};

const playDub = async (data) => {
  if (!soundInit) {
    const bgMusicUrl = await loadResource("bgMusic", "audio");
    bgPlayer = new Howl({
      src: [bgMusicUrl],
      format: ["mp3"],
      volume: 0, // 初始音量为 0
      loop: true,
      onplay: function () {
        soundInit = true;
        bgPlayer.fade(0, 0.05, 3000); // 从 0 音量渐变到目标值，持续 3 秒
      },
    });
    bgPlayer.play();
  }
  const dubMap = config.audioMap;
  if (dubPlayer) {
    dubPlayer.unload();
  }
  if (!dubMap[data.node_name]) {
    return;
  } else {
    // const url = `${config.resourceUrl}${dubMap[data.node_name].url}`;
    const url = await loadResource(data.node_name, "audio");
    dubPlayer = new Howl({
      src: [url],
      format: ["mp3"],
      volume: 0.3,
    });
    dubPlayer.play();
  }
};

const handleCountDown = () => {
  /**
   * 倒计时选项，
   * 非第四章:
   *  不在倒计时黑名单中的，有打字机效果的，从打字机效果结束开始
   *  没有打字机效果，且不在黑名单中的，需要handleScene中手动触发，直接开始倒计时
   * 第四章:
   *  轮到自己的回合，由当地组件触发，开始倒计时
   *  选择完成后，由当地组件触发，倒计时需结束
   *  没有选择，倒计时结束后，向当地组件发送countdown-over事件，不可自行提交
   */
  eventBus.on("typewriter-finished", () => {
    if (
      countDownBlackList.value.indexOf(nodeName.value) == -1 &&
      nodeType.value != "reward_node" &&
      content.value.textsTypewriter
    ) {
      startCountDown();
    }
  });
  eventBus.on("start-countdown", () => {
    startCountDown();
  });
  eventBus.on("stop-countdown", () => {
    clearInterval(countdownTimer);
  });
  // 非第四章，倒计时结束，提交“-”
  // 第四章，倒计时结束，不予处理，等当地组件自行完成流程后处理
  eventBus.on("countdown-over", () => {
    clearInterval(countdownTimer);
    if (nodeType.value != "reward_node" && nodeType.value != "diag_choice_node") {
      ws.send(
        JSON.stringify({
          type: "option_selected",
          action_state: "-",
        })
      );
    }
  });
};

const startCountDown = () => {
  if (process.env.NODE_ENV == "development") {
    // return;
  }

  if (["preface_node", "chapter_choice_node"].indexOf(nodeType.value) != -1) {
    return;
  }
  clearInterval(countdownTimer);
  const targetTime = moment().add(countdownSecond.value + 1, "seconds"); // 目标时间为当前时间 + 30 秒
  countdownTimer = setInterval(() => {
    const remaining = targetTime.diff(moment(), "seconds"); // 计算剩余秒数
    countdownSecond.value = remaining;
    if (remaining <= 0) {
      clearInterval(countdownTimer);
      eventBus.emit("countdown-over", null);
    }
  }, 1000);
};

const handleState = (data) => {
  const roleOrder = data.order;
  const stateObj = data.state_obj;
  const myIndex = roleOrder.indexOf(roleName);
  // 自己的回合
  if (myIndex > 0 && !stateObj[roleOrder[myIndex - 1]] && data.order_maintain) {
    youTurnInActive.value = true;
  } else {
    youTurnInActive.value = false;
  }
  roleOrder.forEach((role) => {
    const userAction = stateObj[role];
    actionList.value.push({
      roleName: role,
      type: (role == role) == roleName ? "other-player" : "yourself",
      stateName: userAction ? userAction.state_name : "尚未操作",
    });
  });
};

const handlePingPong = () => {
  if (process.env.NODE_ENV == "development") {
    // return;
  }
  pingPongTimer = setTimeout(() => {
    if (ws.readyState == WebSocket.OPEN) {
      ws.send(
        JSON.stringify({
          type: "ping",
        })
      );
    }
  }, 5000);
};

onMounted(async () => {
  await createGame();
  initWebSocket();
  handlePingPong();
  listenSubmitStates();
  handleCountDown();
});

const listenSubmitStates = () => {
  eventBus.on("submitState", (data: any) => {
    const { scene, submittedStates } = data;
    ws.send(
      JSON.stringify({
        type: "option_selected",
        action_state: submittedStates,
      })
    );
    // store.commit("SceneStack/add2Stack", {
    //   scene,
    //   submittedStates,
    // });
  });
};

onUnmounted(() => {
  wsShouldClose = true;
  if (ws) {
    ws.close();
  }
  if (bgPlayer) {
    bgPlayer.unload();
  }
  if (dubPlayer) {
    dubPlayer.unload();
  }
  if (pingPongTimer) {
    clearTimeout(pingPongTimer);
  }
  eventBus.offAll();
});

const popBackground = () => {
  ElMessageBox.alert(
    content.value.texts.join(""),
    "",

    {
      confirmButtonText: "确定",
      dangerouslyUseHTMLString: true,
    }
  );
};
</script>

<style scoped>
.game-room {
  width: 100%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;

  .timer {
    margin: 0 auto;
    font-size: 18px;
    vertical-align: middle;
    font-weight: bold;

    .timer-bold {
      position: relative;
      top: -2px;
      bottom: 2px;
      vertical-align: middle;
      font-size: 28px;
    }
  }

  .chapter {
    margin: 0 auto;
    font-size: 16px;
    font-weight: bold;
  }

  .bg-container {
    flex: 2;
    margin-top: 10px;
    /* background: #fff; */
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
      padding: 0px 10px 0 10px;

      border-radius: 8px;
      margin-bottom: 10px;

      .img-container {
        margin-bottom: 10px;

        .img {
          width: 100%;
          aspect-ratio: 16 / 12;
          object-fit: cover;
          /* max-height: 200px; */
          height: auto;
          margin-top: 10px;
          border-radius: 4px;
        }
      }

      .text_material {
        margin-bottom: 10px;
      }
    }
  }
}
</style>
