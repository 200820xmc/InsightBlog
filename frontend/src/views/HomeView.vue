<script setup lang="ts">
import HeroProfile from "../components/HeroProfile.vue";
</script>

<template>
  <div class="home-page">
    <HeroProfile />

    <section class="latest-posts">
      <div>
        <p class="section-label">LATEST POSTS</p>
        <h2>最新文章</h2>
      </div>

      <p class="stage-message">
        下一阶段将从 FastAPI 获取并展示已发布文章。
      </p>
    </section>
  </div>
</template>

<style scoped>
.latest-posts {
  padding: 24px 0 88px;
}

.section-label {
  margin: 0 0 10px;
  color: var(--color-accent);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

h2 {
  margin: 0;
  color: var(--color-heading);
  font-size: 28px;
}

.stage-message {
  margin: 28px 0 0;
  padding: 24px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  background: var(--color-surface);
  color: var(--color-text-secondary);
  line-height: 1.7;
}
</style>
