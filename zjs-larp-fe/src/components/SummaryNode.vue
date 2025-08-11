<template>
  <div class="bg-container">
    <div class="material" v-if="btnShow == '智能分析' || content.nodeName == '4章总结'">
      <div class="scene_title" v-html="content.title" v-show="content.title"></div>
      <div class="score" v-if="Number.isFinite(content.choiceReward)">
        <score :percentage="content.choiceReward" />
      </div>
      <div class="img-container" v-for="img in content.imgs">
        <img :src="img" alt="Image" class="img" :class="{ 'ratio-img': !imgFull(img) }" />
      </div>
      <div class="typewriter-container">
        <div v-typewriter="{ active: content.textsTypewriter, html: content.texts }"></div>
      </div>
    </div>
    <assessment-card v-else :slideList="content.attachment['comment_obj']"></assessment-card>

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
import AssessmentCard from "@/components/UI-widget/AssessmentCard.vue";
import EventBus from "@/utils/bus.ts";

const eventBus = new EventBus();

const props = defineProps({
  ws: {
    type: WebSocket,
  },
});

let scene = null;
let btnShow = ref("智能分析");

const content = ref({
  nodeName: "",
  imgs: [],
  texts: [],
  textsTypewriter: false,
  title: "",
  chapter: "",
  reward: {},
  choiceReward: null,
  attachment: {}
});

onBeforeMount(() => {
  eventBus.on("summary_node", (data) => {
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
  } else if (content.value.nodeName == "4章总结") {
    btnShow.value = "继续";
  } else if (/\d章总结/.test(content.value.nodeName)) {
    btnShow.value = "智能分析";
  }
  content.value.title = data.title;
  content.value.textsTypewriter = data.texts_typewriter;
  content.value.chapter = data.chapter;
  content.value.imgs = data.imgs;
  content.value.choiceReward = data.attachment.reward;
  content.value.attachment = data.attachment;
  content.value.texts = data.texts;
  const colorList = [
    {
      'border': 'border-red-500',
      'bg': 'bg-red-50'
    },
    {
      'border': 'border-green-500',
      'bg': 'bg-green-50'
    },
    {
      'border': 'border-blue-500',
      'bg': 'bg-blue-50'
    },
    {
      'border': 'border-yellow-500',
      'bg': 'bg-yellow-50'
    },
    {
      'border': 'border-purple-500',
      'bg': 'bg-purple-50'
    }
  ]
  let stage = 0
  let index = 0
  const summaryText = {
    title: [],
    items: [],
    tail: []
  }
  for (let text of data.texts) {
    if (/^\d/.test(text)) {
      text = `<div class="rounded-lg border-l-4 ${colorList[index]['border']} px-4 mb-2 ${colorList[index]['bg']}">
          <div class="py-1">${text}</div>
          </div>`
      summaryText.items.push(text);
      stage += 1
      index = (index + 1) % colorList.length
    } else if (stage == 0) {
      summaryText.title.push(text);
    } else {
      summaryText.tail.push(text);
      stage += 1
    }
  }
  let text = summaryText.title.join('</br>')
  text += `<div class="mt-2">${summaryText.items.join('')}<div>`
  text += `<div class="mt-2">${summaryText.tail.join('</br>')}</div>`
  content.value.texts = [text]
};

const handleSubmit = async (event) => {
  if (btnShow.value == "智能分析") {
    btnShow.value = "继续";
    return
  }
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
    font-size: 16px;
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
        margin: 6px auto;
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
