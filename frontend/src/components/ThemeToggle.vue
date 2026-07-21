<script setup lang="ts">
import { computed } from "vue";

import { useThemeStore } from "../stores/theme";

const themeStore = useThemeStore();

// 根据当前主题提供清晰的按钮说明和符号。
const buttonLabel = computed(() => (
  themeStore.mode === "dark"
    ? "切换到亮色主题"
    : "切换到暗色主题"
));

const themeSymbol = computed(() => (
  themeStore.mode === "dark" ? "☀" : "☾"
));
</script>

<template>
  <button
    class="theme-toggle"
    type="button"
    :aria-label="buttonLabel"
    :title="buttonLabel"
    @click="themeStore.toggleTheme"
  >
    <span aria-hidden="true">{{ themeSymbol }}</span>
  </button>
</template>

<style scoped>
.theme-toggle {
  display: grid;
  width: 36px;
  height: 36px;
  padding: 0;
  place-items: center;
  border: 1px solid transparent;
  border-radius: 50%;
  color: var(--color-text-secondary);
  background: transparent;
  cursor: pointer;
  transition:
    color var(--transition-fast),
    border-color var(--transition-fast),
    background-color var(--transition-fast),
    transform var(--transition-fast);
}

.theme-toggle:hover {
  color: var(--color-accent);
  border-color: var(--color-border);
  background: var(--color-surface);
  transform: rotate(12deg);
}
</style>
