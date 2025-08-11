<template>
  <div class="assessment-card-container">
    <swiper :effect="'cards'" :grabCursor="true" :modules="modules"
      :cardsEffect="{ perSlideRotate: 1, slideShadows: true }" class="mySwiper">
      <swiper-slide v-for="(item, index) in computedSlideList" :key="index" :class="[
        'flex flex-col justify-between h-full shadow-lg',
        index % 5 === 0 && 'bg-gradient-to-br from-sky-100 to-blue-300',
        index % 5 === 1 && 'bg-gradient-to-br from-indigo-100 to-purple-300',
        index % 5 === 2 && 'bg-gradient-to-br from-cyan-100 to-teal-300',
        index % 5 === 3 && 'bg-gradient-to-br from-blue-100 to-violet-300',
        index % 5 === 4 && 'bg-gradient-to-br from-emerald-100 to-blue-300'
      ]">
        <div v-if="item.correct" class="w-full text-center mt-2 -mb-3">
          <font-awesome-icon icon="fa-trophy" class="text-[18px] shrink-0 text-amber-500" />
          <span class="text-xs text-amber-500">+1</span>
        </div>
        <div class="question-section px-4 py-4 border-b border-blue-200 text-xs">
          <div class="flex items-start ">
            <!-- <MessageCircleQuestion class="w-4 h-4 mr-3 ml-1 shrink-0 text-blue-500"/> -->
            <font-awesome-icon icon="fa-circle-question" class="text-[16px] mr-2 ml-2 shrink-0 text-blue-500" />
            <div class="font-medium">{{ item.question }}</div>
          </div>
        </div>
        <div class="overflow-y-scroll" :class="{ 'h-99': !item.correct, 'h-90': item.correct }">
          <div class="flex-grow px-4 py-2">
            <div class="user-choices mb-2 rounded-lg p-2 shadow-sm" :class="{ 'bg-red-50': !item.correct, 'bg-green-50': item.correct }">
              <div class="flex items-center mb-1">
                <!-- <UserPen class="w-4 h-4 mr-2 shrink-0 text-red-400"/> -->
                <font-awesome-icon icon="fa-circle-user" class="text-[16px] mr-2 shrink-0" :class="{ 'text-red-400': !item.correct, 'text-green-400': item.correct }" />
                <div class="text-xs font-extrabold">您的选择</div>
              </div>

              <div class="text-xs text-gray-500 leading-normal" v-for="(question, index) in item.user_choices">
                {{ index + 1 }}. {{ question }}
              </div>
              <div class="text-xs text-gray-500 leading-normal" v-if="!item.user_choices.length">
                本题您未做选择
              </div>
            </div>

            <div class="best-choices mb-2 bg-green-50 rounded-lg p-2">
              <div class="flex items-center mb-1">
                <!-- <SmilePlus class="w-4 h-4 mr-2 shrink-0 text-green-400"/> -->
                <font-awesome-icon icon="fa-circle-check" class="text-[16px] mr-2 shrink-0 text-green-400" />

                <div class="text-xs font-extrabold">最优答案</div>
              </div>

              <div class="text-xs text-gray-500 leading-normal" v-for="(question, index) in item.best_choices">
                {{ index + 1 }}. {{ question }}
              </div>
            </div>

            <div class="assessment mb-2 bg-blue-50 rounded-lg p-2">
              <div class="flex items-center mb-1">
                <!-- <Bot class="w-4 h-4 mr-2 shrink-0 text-blue-500"/> -->
                <font-awesome-icon icon="fa-robot" class="text-[16px] mr-2 shrink-0 text-blue-500" />
                <div class="text-xs font-extrabold">智能分析</div>
              </div>
              <div class="text-xs text-gray-500 leading-normal">{{ item.comment }}</div>
            </div>
          </div>
        </div>
        <div class="absolute card-footer px-4 py-2 text-xs text-right text-gray-500 bottom-1">
          智能分析 {{ index + 1 }}/{{ props.slideList.length }}
        </div>
      </swiper-slide>
    </swiper>
  </div>
</template>

<script setup lang="ts">
import { Swiper, SwiperSlide } from 'swiper/vue';
import 'swiper/css';
import 'swiper/css/effect-cards';
import { EffectCards } from 'swiper/modules';
import { computed } from 'vue';
import { isEqual } from 'lodash-es';

// import { MessageCircleQuestion, UserPen, SmilePlus, Bot } from 'lucide-vue-next';

const modules = [EffectCards]
interface AssessmentObj {
  question: string;
  user_choices: string[];
  best_choices: string[];
  comment: string;
}
const computedSlideList = computed(() => {
  return props.slideList.map(item => ({
    ...item,
    correct: isEqual(item.user_choices.sort(), item.best_choices.sort()),
  }))
})
const props = defineProps({
  slideList: {
    type: Array<AssessmentObj>,
    default: [],
  },
});

</script>

<style scoped>
.assessment-card-container {
  overflow: hidden;
}

.swiper {
  margin: 50px auto;
  width: 280px;
  height: 500px;
}

.swiper-slide {
  border-radius: 18px;
}
</style>
