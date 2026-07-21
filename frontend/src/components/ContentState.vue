<script setup lang="ts">
withDefaults(
  defineProps<{
    title: string;
    description: string;
    loading?: boolean;
  }>(),
  {
    loading: false,
  },
);
</script>

<template>
  <div class="content-state" :aria-busy="loading">
    <span v-if="loading" class="loader" aria-hidden="true"></span>
    <div>
      <h3>{{ title }}</h3>
      <p>{{ description }}</p>
    </div>
  </div>
</template>

<style scoped>
.content-state {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  background: var(--color-surface);
}

h3,
p {
  margin: 0;
}

h3 {
  color: var(--color-heading);
  font-size: 17px;
}

p {
  margin-top: 6px;
  color: var(--color-text-secondary);
  line-height: 1.6;
}

.loader {
  width: 22px;
  height: 22px;
  flex: 0 0 auto;
  border: 2px solid var(--color-border);
  border-top-color: var(--color-accent);
  border-radius: 50%;
  animation: spin 800ms linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .loader {
    animation: none;
  }
}
</style>
