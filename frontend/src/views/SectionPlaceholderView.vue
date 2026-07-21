<script setup lang="ts">
defineProps<{
  title: string;
  description: string;
}>();
</script>

<template>
  <section class="section-placeholder">
    <p class="eyebrow">INSIGHTBLOG</p>
    <h1>{{ title }}</h1>
    <p>{{ description }}</p>
  </section>
</template>

<style scoped>
.section-placeholder {
  min-height: 55vh;
  padding: 88px 0;
}

.eyebrow {
  margin: 0 0 14px;
  color: var(--color-accent);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

h1 {
  margin: 0;
  color: var(--color-heading);
  font-size: clamp(38px, 7vw, 58px);
}

p:last-child {
  max-width: 560px;
  margin: 20px 0 0;
  color: var(--color-text-secondary);
  font-size: 17px;
  line-height: 1.8;
}
</style>
