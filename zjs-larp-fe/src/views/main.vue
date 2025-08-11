<template>
</template>


<style scoped></style>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { getActiveGame } from "@/api/game.ts";
const router = useRouter();
const route = useRoute();
onMounted(async () => {
  const storedName = localStorage.getItem("userName");
  const storedPhone = localStorage.getItem("userPhone");
  const data = await getActiveGame(storedName, storedPhone);
  if (data) {
    const userId = data['user_id'];
    const gameId = data['game_id'];
    const roleName = data['role_name'];
    const query = { ...route.query };
    router.replace({
      path: "/game",
      query: {
        userId,
        game_id: gameId,
        roleName,
        token: query.token,
      },
    })
  } else {
    router.replace({
      path: "/enterGame",
      query: {
        token: route.query.token,
      },
    });
  }
});
</script>