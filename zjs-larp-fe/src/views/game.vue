<template>
  <div class="app">
    <div class="logo">
      <img src="@/assets/logo.png" />
    </div>
    <GameRoom />
  </div>
</template>

<script setup>
import GameRoom from "@/components/GameRoom.vue";
</script>

<style scoped>
.app {
  font-size: 10px;
  background-color: #e9f4ff;
  height: 100vh;
  padding: 6px 16px;
  .title {
    font-size: 16px;
    text-align: center;
    margin-bottom: 10px;
  }
  .logo {
    width: 170px;
    height: 36px;
    margin-bottom: 0px;
    img {
      width: 100%;
      height: 100%;
    }
  }
}
</style>
