import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import 'ant-design-vue/dist/reset.css'
import App from './App.vue'
import router from '@/router/router.ts';
import { Typewriter } from '@/components/Typewriter.ts'
import store from '@/store/store.ts';
import { library } from '@fortawesome/fontawesome-svg-core'
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome'
import '@/assets/tailwind.css'

import '@/element.scss'
import 'animate.css';
import { faCircleQuestion, faCircleUser, faCircleCheck, faRobot, faTrophy } from '@fortawesome/free-solid-svg-icons'

// 将图标添加到库中（避免引入整个图标包）
library.add(faCircleQuestion, faCircleUser, faCircleCheck, faRobot, faTrophy)



const app = createApp(App)
app.directive('typewriter', Typewriter)
app.use(router)
app.use(store)
app.component('FontAwesomeIcon', FontAwesomeIcon)
app.mount('#app')


const docEl = document.documentElement;
const deviceWidth = window.innerWidth // 获取设备宽度
const fontSize = (deviceWidth / 390) * 16;
docEl.style.fontSize = `${fontSize}px`;
