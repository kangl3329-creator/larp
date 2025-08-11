<template>
  <div class="bg-container">
    <div class="material">
      <div class="scene_title" v-html="content.title" v-show="content.title"></div>
      <div
        class="score"
        v-if="Number.isFinite(content.choiceReward) && content.nodeName != '6章总结'"
      >
        <!-- <div class="score-detail">本章得分{{ content.choiceReward }}/100</div> -->
        <score :percentage="content.choiceReward" />
      </div>
      <div class="img-container" v-for="img in content.imgs">
        <img :src="img" alt="Image" class="img" :class="{ 'ratio-img': !imgFull(img) }" />
      </div>
      <div class="typewriter-container">
        <div
          v-typewriter="{ active: content.textsTypewriter, html: content.texts }"
        ></div>
      </div>
    </div>

    <div class="interaction-area">
      <!-- <el-button tabindex="-1" @click="handleSubmit" type="primary" class="submit" color="#626aef">
        继续
      </el-button> -->
      <larp-button class="submit" :btnClick="handleSubmit">{{ btnShow }}</larp-button>
    </div>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue";
import { onBeforeMount, onUnmounted } from "vue";
import { imgFull } from "@/components/Game.ts";
import LarpButton from "@/components/UI-widget/LarpButton.vue";
import Score from "@/components/UI-widget/Score.vue";
import EventBus from "@/utils/bus.ts";

const eventBus = new EventBus();

const props = defineProps({
  ws: {
    type: WebSocket,
  },
});

let scene = null;
let btnShow = ref("继续");

const content = ref({
  nodeName: "",
  imgs: [],
  texts: [],
  textsTypewriter: false,
  title: "",
  chapter: "",
  reward: {},
  choiceReward: null,
});

onBeforeMount(() => {
  eventBus.on("background_node", (data) => {
    handleData(data);
  });
});

onUnmounted(() => {
  eventBus.offAll();
});

const handleData = (data) => {
  scene = data;
  content.value.nodeName = data.node_name;
  if (content.value.nodeName == "沥心沙案例介绍") {
    btnShow.value = "开始";
  } else if (content.value.nodeName == "6章总结") {
    btnShow.value = "完成";
  } else {
    btnShow.value = "继续";
  }
  content.value.title = data.title;
  content.value.textsTypewriter = data.texts_typewriter;
  content.value.chapter = data.chapter;
  content.value.imgs = data.imgs;
  content.value.choiceReward = data.attachment.reward;
  if (content.value.nodeName != "6章总结") {
    content.value.texts = data.texts;
  } else {
    if (content.value.choiceReward >= 0 && content.value.choiceReward <= 30) {
      content.value.texts = [data.texts[0]];
      content.value.imgs = [data.imgs[0]];
    } else if (content.value.choiceReward >= 31 && content.value.choiceReward <= 60) {
      content.value.texts = [data.texts[1]];
      content.value.imgs = [data.imgs[1]];
    } else if (content.value.choiceReward >= 61 && content.value.choiceReward <= 90) {
      content.value.texts = [data.texts[2]];
      content.value.imgs = [data.imgs[2]];
    } else {
      content.value.texts = [data.texts[3]];
      content.value.imgs = [data.imgs[3]];
    }
  }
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
.game-room {
  width: 100%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;

  .chapter {
    margin: 0 auto;
    font-size: 18px;
    font-weight: bold;
  }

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
      padding: 0px 10px 0 10px;

      border-radius: 8px;
      margin-bottom: 10px;

      .score {
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 10px;

        .score-detail {
          margin: 20px auto;
          font-size: 18px;
          font-weight: bold;
        }
      }

      .img-container {
        margin-bottom: 10px;

        .img {
          width: 100%;
          object-fit: cover;
          height: auto;
          margin-top: 10px;
          border-radius: 4px;
        }

        .ratio-img {
          aspect-ratio: 16 / 9;
        }
      }

      .text_material {
        margin: 20px 0;
      }
    }
  }

  .reward-container {
    height: 200px;
    border-radius: 20px;
    padding: 10px 4px;
    border-width: 1px;
    border-style: solid;
    background: #fff;

    .reward-item {
      display: flex;
      margin-bottom: 15px;

      .title {
        width: 120px;
        font-size: 16px;
      }

      .progress-container {
        background: green;
        height: 20px;
        width: 100%;
        border-radius: 20px;
        border-width: 1px;
        border-style: solid;

        .progress-bar {
          background: red;
          height: 100%;
          border-radius: 20px;
          border-right: 1px solid;
        }
      }
    }
  }

  .interaction-continer {
    flex: 1;

    .message {
      height: 100px;
      overflow-y: auto;
      border: 1px solid #eee;
      border-radius: 8px;
      padding: 10px;
      margin-bottom: 20px;
    }

    .message-item {
      margin: 8px 0;
      padding: 8px;
      border-radius: 4px;
    }

    .other-player {
      background-color: red;
    }

    .yourself {
      background-color: #e0f7fa;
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
</style>
