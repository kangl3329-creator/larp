<template>
  <div class="bg-container">
    <div class="material">
      <div class="scene_title" v-html="content.title" v-show="content.title"></div>
      <div class="img-container" v-for="img in content.imgs">
        <img :src="img" alt="Image" class="img" />
      </div>
      <div class="typewriter-container">
        <div v-typewriter="{ active: content.textsTypewriter, html: content.texts }"></div>
      </div>
    </div>

    <div class="interaction-area">
      <larp-button class="submit" :btnClick="handleSubmit">完成</larp-button>
    </div>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue";
import { onBeforeMount, onUnmounted } from "vue";
import LarpButton from "@/components/UI-widget/LarpButton.vue";
import EventBus from "@/utils/bus.ts";

const eventBus = new EventBus();

const props = defineProps({
  ws: {
    type: WebSocket,
  },
});

let scene = null;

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

const colorList = [
    {
      'border': 'border-purple-500',
      'bg': 'bg-purple-50'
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
      'border': 'border-red-500',
      'bg': 'bg-red-50'
    }
  ]

onBeforeMount(() => {
  eventBus.on("final_summary_node", (data) => {
    handleData(data);
  });
});

onUnmounted(() => {
  eventBus.offAll();
});

const handleData = (data) => {
  let commentObj = null;
  scene = data;
  content.value.nodeName = data.node_name;
  content.value.title = data.title;
  content.value.textsTypewriter = data.texts_typewriter;
  content.value.chapter = data.chapter;
  content.value.imgs = data.imgs;
  content.value.choiceReward = data.attachment.reward;
  content.value.attachment = data.attachment;
  if (content.value.choiceReward >= 0 && content.value.choiceReward <= 30) {
    commentObj = JSON.parse(data.texts[0]);
    content.value.imgs = [data.imgs[0]];
  } else if (content.value.choiceReward >= 31 && content.value.choiceReward <= 60) {
    commentObj = JSON.parse(data.texts[1]);
    content.value.imgs = [data.imgs[1]];
  } else if (content.value.choiceReward >= 61 && content.value.choiceReward <= 90) {
    commentObj = JSON.parse(data.texts[2]);
    content.value.imgs = [data.imgs[2]];
  } else {
    commentObj = JSON.parse(data.texts[3]);
    content.value.imgs = [data.imgs[3]];
  }

  let { title, brief, suggestion } = commentObj
  let text = `
  <div class="flex items-center mb-2">
    <div class="w-1 h-8 bg-blue-500 rounded-full mr-3"></div>
    <div class="text-xl font-bold text-gray-800">${title}</div>
  </div>
  <div class="text-gray-600 mb-3">${brief}</div>
  <div class="font-extrabold text-base">建议：</div>
  `
  suggestion.forEach((element, index) => {
    text += `
    <div class="flex items-center text-gray-700">
      <div class="mt-1.5 rounded-lg border-l-4 ${colorList[index]['border']} p-2 ${colorList[index]['bg']} leading-normal">
        <span class="font-bold">${element.split('：')[0]}：</span> ${element.split('：')[1]}
      </div>
    </div>
    `

  });
  content.value.texts = [text];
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
        margin-bottom: 10px;

        .score-detail {
          margin: 20px auto;
          font-size: 18px;
          font-weight: bold;
        }
      }

      .img-container {
        margin: 0 auto;
        width: 80%;
        margin-bottom: 10px;

        .img {
          width: 100%;
          object-fit: cover;
          height: auto;
          margin-top: 10px;
          border-radius: 50%;
          aspect-ratio: 1 / 1;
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
