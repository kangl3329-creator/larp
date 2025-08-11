<template>
  <div class="game-room">
    <div class="welcome">欢迎使用</div>
    <el-form ref="formDataRef" style="max-width: 600px" :model="formData" status-icon label-width="auto"
      class="info-form">
      <el-form-item>
        <el-input :prefix-icon="User" class="input-item" autocomplete="off" placeholder="请输入您的姓名"
          v-model="formData.name" />
      </el-form-item>
      <el-form-item>
        <el-input :prefix-icon="Cellphone" class="input-item" autocomplete="off" placeholder="请输入您的手机号"
          v-model="formData.phone" />
      </el-form-item>
    </el-form>
    <div class="loading-container" v-show="percentage < 99">
      <div class="loading-text" v-if="resourceUpgrade">升级资源中...</div>
      <div class="loading-text" v-else>资源加载中...</div>
      <el-progress class="progress" :text-inside="true" :stroke-width="26" :percentage="percentage" :striped-flow="true"
        :striped="true" :format="format">
      </el-progress>
    </div>
    <LarpButton :btnClick="submitForm" :disabled="false" class="submit" type="primary" v-if="percentage >= 99">
      登录
    </LarpButton>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, onMounted, onUnmounted } from "vue";
import { login } from "@/api/login.ts";
import { useRoute, useRouter } from "vue-router";
import LarpButton from "@/components/UI-widget/LarpButton.vue";
import type { FormInstance } from "element-plus";
import { User, Cellphone } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import EventBus from "@/utils/bus.ts";
import config from "@/config/config.ts";
import { saveResource, ifClearResource } from "@/utils/loadSource.ts";


const eventBus = new EventBus();
const formDataRef = ref<FormInstance>();
const route = useRoute();
const router = useRouter();
const percentage = ref(0);
const resourceList = ref([]);
let resourceUpgrade = ref(false);

const formData = reactive({
  name: "",
  phone: "",
});

const format = (percentage) =>
  percentage === 100 ? "Full" : `${Math.floor(percentage)}%`;

const submitForm = async () => {
  const phoneRegex = /^1[3-9]\d{9}$/; // 中国大陆手机号码正则表达式

  if (!formData.name) {
    ElMessage.error("请输入姓名");
  } else if (!phoneRegex.test(formData.phone)) {
    ElMessage.error("请输入有效的中国大陆手机号码");
  } else {
    const res = await login(formData.name, formData.phone);

    // 将用户名和手机号存储到 localStorage
    localStorage.setItem("userName", formData.name);
    localStorage.setItem("userPhone", formData.phone);

    router.replace({
      path: "/game",
      query: {
        userId: res["user_id"],
        token: route.query.token,
      },
    });
  }
};

// 在组件挂载时，从 localStorage 中读取数据
onMounted(async () => {
  const storedName = localStorage.getItem("userName");
  const storedPhone = localStorage.getItem("userPhone");

  if (storedName) {
    formData.name = storedName;
  }
  if (storedPhone) {
    formData.phone = storedPhone;
  }
  eventBus.on("addPercentage", (message) => {
    addPercentage(message);
  });
  await preloadResource();
});

onUnmounted(() => {
  eventBus.offAll();
});

const addPercentage = (message) => {
  const { progress, name } = message;
  const resource = resourceList.value.find((item) => {
    if (item.name === name) {
      return item
    }
  });
  // 按权重求和
  const total = resourceList.value.reduce((acc, cur) => acc + cur.fWeight, 0);
  percentage.value += (progress * (resource['fWeight'] ? resource['fWeight'] : 1) / total) * 100;
};

async function preloadResource() {
  resourceUpgrade.value = await ifClearResource();
  const audioMap = config.audioMap;
  const imgMap = config.imgMap;
  const chapter = [0, 1, 2, 3, 4, 5, 6];
  let total = 0;
  for (const chapterId of chapter) {
    const imgList = imgMap[chapterId];
    for (const img of imgList) {
      const name = img;
      const imgUrl = `${config.resourceUrl}/${img}.png`;
      resourceList.value.push({
        url: imgUrl,
        name: name,
        type: "img",
        fWeight: 1,
      });
    }
  }
  for (const nodeId of Object.keys(audioMap)) {
    const node = audioMap[nodeId];
    const name = nodeId;
    const audioUrl = `${config.resourceUrl}/${node.url}`;
    resourceList.value.push({
      url: audioUrl,
      name: name,
      type: "audio",
      fWeight: node.fWeight ? node.fWeight : 1,
    });
  }
  total = resourceList.value.length;
  for (const resource of resourceList.value) {
    await saveResource(resource.url, resource.name, resource.type);
  }
}
</script>

<style scoped>
.game-room {
  width: 100%;
  margin-top: 20vh;
  height: 40vh;
  display: flex;
  flex-direction: column;
  justify-content: space-around;
  background-color: #fff;
  border-radius: 30px;
  padding: 20px;

  .welcome {
    font-size: 24px;
    font-weight: bold;
    text-align: left;
    margin-bottom: 20px;
  }

  ::v-deep .info-form {
    width: 100%;
    height: 100%;
    margin: 0 auto;
    padding: 20px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;

    .input-item {
      height: 30px;
      margin-bottom: 10px;
    }
  }

  .loading-container {
    position: relative;
    margin-top: 20px;
    width: 100%;
    height: 30px;

    .loading-text {
      margin-bottom: 10px;
      width: 100%;
      text-align: center;
    }
  }

  .submit {
    margin-top: 20px;
    height: 30px;
    width: 100%;
    display: flex;
    justify-content: center;
    align-items: center;
    line-height: 30px;
  }
}
</style>
