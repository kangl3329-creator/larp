<template>
  <button class="custom-button" :class="{ animate: isAnimating, disabled: disabled }" @click="handleClickDebounce">
    <slot></slot>
  </button>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { debounce } from 'lodash-es';

// 定义动画状态
const isAnimating = ref(false);

const props = defineProps({
  disabled: {
    type: Boolean,
    default: false,
  },
  btnClick: {
    type: Function,
    default: () => { },
  }
});

// 处理点击事件
const handleClick = () => {
  if (props.disabled) return; // 如果禁用，则不触发动画
  props.btnClick(); // 触发外部点击事件
  isAnimating.value = true; // 触发动画
  setTimeout(() => {
    isAnimating.value = false; // 动画结束
  }, 100); // 动画持续时间
};

const handleClickDebounce = debounce(handleClick, 500, { leading: true, trailing: false });

</script>

<style>
.custom-button {
  padding: 8px 20px;
  font-size: 16px;
  color: white;
  background-color: oklch(0.707 0.165 254.624);
  border: none;
  border-radius: 5px;
  cursor: pointer;
  outline: none;
  transition: background-color 0.3s ease, transform 0.3s ease;
}

.custom-button.animate {
  transform: scale(0.95);
  /* background-color: #004080; */
  background-color: #0056b3;
}

.custom-button.disabled {
  background-color: #ccc;
  cursor: not-allowed;
}
</style>
