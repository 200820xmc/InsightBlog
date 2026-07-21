<script setup lang="ts">
// 所有没有匹配到路由的地址都会显示该页面。
</script>

<template>
  <section class="not-found">
    <p class="error-code">404</p>

    <h1>页面不存在</h1>

    <p class="description">
      你访问的页面可能已经被移动或删除。
    </p>

    <RouterLink class="back-link" to="/">
      返回首页
    </RouterLink>
  </section>
</template>

<style scoped>
.not-found {
  padding: 120px 0;
  text-align: center;
}

.error-code {
  margin: 0;
  color: var(--color-accent);
  font-size: 72px;
  font-weight: 800;
  line-height: 1;
}

h1 {
  margin: 20px 0 0;
  color: var(--color-heading);
}

.description {
  margin: 16px 0 0;
  color: var(--color-text-secondary);
}

.back-link {
  display: inline-block;
  margin-top: 32px;
  padding: 10px 18px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);

  background: var(--color-surface);

  transition:
    color var(--transition-fast),
    border-color var(--transition-fast),
    background-color var(--transition-fast);
}

.back-link:hover {
  color: var(--color-accent);
  border-color: var(--color-accent);
  background: var(--color-surface-hover);
}
</style>