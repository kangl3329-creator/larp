
import { createRouter, createWebHistory, createWebHashHistory, RouteRecordRaw } from 'vue-router'
import game from '@/views/game.vue'
import enterGame from '@/views/enterGame.vue'
import main from '@/views/main.vue'
import score from '@/views/score.vue'
import invalid from '@/views/invalid.vue'
import createGame from '@/views/createGame.vue'
const routes: Array<RouteRecordRaw> = [
    {
        path: '/entrance',
        name: 'main',
        component: main,
    },
    {
        path: '/game',
        name: 'room',
        component: game,
    },
    {
        path: '/enterGame',
        name: 'enterGame',
        component: enterGame,
    },
    {
        path: '/score',
        name: 'score',
        component: score,
    },
    {
        path: '/invalid',
        name: 'invalid',
        component: invalid,
    },
    {
        path: '/createGame',
        name: 'createGame',
        component: createGame,
    }
];

const router = createRouter({
    history: createWebHashHistory(),
    routes
});

export default router;