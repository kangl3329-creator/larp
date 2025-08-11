<template>
  <div class="container">
    <LarpButton :btnClick="handleCountScore" type="primary">
      {{ hint }}
    </LarpButton>
  </div>
</template>

<script setup>
import { countScore } from "@/api/game.ts";
import { ref } from "vue";
import LarpButton from "@/components/UI-widget/LarpButton.vue";

const hint = ref("查看用户演练情况");
const handleCountScore = async() => {
  hint.value = "正在计算中...";
  await countScore();
  window.location.href = "https://tcne5b236j2k.feishu.cn/base/CXyubNHVoaVjufsmIvgcsOfAnpe?table=tblb4htaGxTpQwhd&view=vew4rDjh1a";
}
</script>

<style scoped>
.container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
}
</style>