<script setup lang="ts">
// 暂不虚构外部账号，先提供博客内部的快捷入口。
const quickLinks = [
  { label: "文章归档", symbol: "⌘", to: "/archives" },
  { label: "文章分类", symbol: "▦", to: "/categories" },
  { label: "文章标签", symbol: "#", to: "/tags" },
];
</script>

<template>
  <div class="social-links" aria-label="博客快捷入口">
    <RouterLink
      v-for="link in quickLinks"
      :key="link.to"
      :to="link.to"
      :aria-label="link.label"
      :title="link.label"
    >
      <span aria-hidden="true">{{ link.symbol }}</span>
    </RouterLink>
  </div>
</template>

<style scoped>
.social-links {
  display: flex;
  margin-top: 24px;
  gap: 12px;
}

.social-links a {
  display: grid;
  width: 38px;
  height: 38px;
  place-items: center;
  border: 1px solid var(--color-border);
  border-radius: 50%;
  color: var(--color-text-secondary);
  background: var(--color-surface);
  font-family: ui-monospace, monospace;
  font-size: 17px;
  font-weight: 700;
  transition:
    color var(--transition-fast),
    border-color var(--transition-fast),
    transform var(--transition-fast);
}

.social-links a:hover {
  color: var(--color-accent);
  border-color: var(--color-accent);
  transform: translateY(-2px);
}
</style>
