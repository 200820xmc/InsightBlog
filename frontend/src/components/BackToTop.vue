<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";

const visible = ref(false);

function updateVisibility(): void {
  visible.value = window.scrollY > 500;
}

function scrollToTop(): void {
  window.scrollTo({ top: 0, behavior: "smooth" });
}

onMounted(() => {
  updateVisibility();
  window.addEventListener("scroll", updateVisibility, { passive: true });
});

onBeforeUnmount(() => {
  window.removeEventListener("scroll", updateVisibility);
});
</script>

<template>
  <Transition name="back-top">
    <button
      v-if="visible"
      class="back-to-top"
      type="button"
      aria-label="返回页面顶部"
      title="返回顶部"
      @click="scrollToTop"
    >
      ↑
    </button>
  </Transition>
</template>

<style scoped>
.back-to-top {
  position: fixed;
  z-index: 15;
  right: 24px;
  bottom: 24px;
  display: grid;
  width: 44px;
  height: 44px;
  place-items: center;
  border: 1px solid var(--color-border);
  border-radius: 50%;
  color: var(--color-heading);
  background: var(--color-surface);
  box-shadow: 0 8px 24px rgb(0 0 0 / 16%);
  cursor: pointer;
}

.back-to-top:hover {
  border-color: var(--color-accent);
  color: var(--color-accent);
}

.back-top-enter-active,
.back-top-leave-active {
  transition: opacity var(--transition-fast), transform var(--transition-fast);
}

.back-top-enter-from,
.back-top-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
