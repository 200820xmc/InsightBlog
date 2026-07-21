<script setup lang="ts">
import { onMounted } from "vue";

import { useBlogStore } from "../stores/blog";
import BlogStats from "./BlogStats.vue";
import SocialLinks from "./SocialLinks.vue";

const blogStore = useBlogStore();

// 首页挂载后加载真实的公开博客统计。
onMounted(() => {
  void blogStore.loadBlogStats();
});
</script>

<template>
  <section class="hero-profile">
    <div class="hero-copy">
      <p class="eyebrow">PERSONAL BLOG</p>

      <h1>
        Hi, I'm <span>Ming.</span>
      </h1>

      <p class="english-tagline">
        Learn deeply. Build patiently. Write clearly.
      </p>

      <p class="chinese-tagline">
        记录技术实践、学习过程与个人思考。
      </p>

      <SocialLinks />
    </div>

    <BlogStats
      :article-count="blogStore.articleCount"
      :category-count="blogStore.categoryCount"
      :tag-count="blogStore.tagCount"
    />
  </section>
</template>

<style scoped>
.hero-profile {
  position: relative;
  display: grid;
  padding: 88px 0 80px;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 48px;
}

/* 使用低透明度线条营造轻微的技术感背景。 */
.hero-profile::before,
.hero-profile::after {
  position: absolute;
  z-index: -1;
  width: 130px;
  height: 1px;
  background: var(--color-border);
  content: "";
  opacity: 0.45;
}

.hero-profile::before {
  top: 56px;
  right: 32px;
  transform: rotate(-12deg);
}

.hero-profile::after {
  right: 8px;
  bottom: 46px;
  transform: rotate(18deg);
}

.eyebrow {
  margin: 0 0 16px;
  color: var(--color-accent);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

h1 {
  margin: 0;
  color: var(--color-heading);
  font-size: clamp(42px, 7vw, 62px);
  line-height: 1.08;
  letter-spacing: -0.05em;
}

h1 span {
  color: var(--color-accent);
}

.english-tagline {
  margin: 22px 0 0;
  color: var(--color-text);
  font-size: 17px;
  line-height: 1.7;
}

.chinese-tagline {
  margin: 4px 0 0;
  color: var(--color-text-secondary);
  line-height: 1.7;
}

@media (max-width: 700px) {
  .hero-profile {
    padding: 64px 0 56px;
    grid-template-columns: 1fr;
    gap: 38px;
  }

  .hero-profile::before,
  .hero-profile::after {
    display: none;
  }

  .blog-stats {
    width: 100%;
  }
}
</style>
