<script setup lang="ts">
import { FastForward, Search } from "@lucide/vue";
import { ref } from "vue";
import { useRouter } from "vue-router";

import { getRandomArticle } from "../api/archive";

const router = useRouter();
const randomLoading = ref(false);

async function openRandomArticle(): Promise<void> {
  if (randomLoading.value) return;
  randomLoading.value = true;
  try {
    const article = await getRandomArticle();
    await router.push(`/articles/${article.slug}`);
  } finally {
    randomLoading.value = false;
  }
}
</script>

<template>
  <div class="social-links" aria-label="博客快捷入口">
    <button
      type="button"
      :disabled="randomLoading"
      aria-label="随机阅读一篇文章"
      title="随机文章"
      @click="openRandomArticle"
    >
      <FastForward class="random-icon" :size="32" aria-hidden="true" />
    </button>

    <a
      href="https://github.com/200820xmc"
      target="_blank"
      rel="noreferrer"
      aria-label="访问 GitHub 主页"
      title="GitHub"
    >
      <svg class="github-icon" viewBox="0 0 19 19" width="34" height="34" aria-hidden="true">
        <use href="/icons.svg#github-icon"></use>
      </svg>
    </a>

    <RouterLink to="/search" aria-label="搜索文章" title="搜索">
      <Search :size="35" aria-hidden="true" />
    </RouterLink>
  </div>
</template>

<style scoped>
.social-links {
  display: flex;
  margin-top: 24px;
  align-items: center;
  gap: 18px;
}

.social-links a,
.social-links button {
  display: grid;
  width: 38px;
  height: 38px;
  padding: 0;
  place-items: center;
  color: var(--color-heading);
  background: transparent;
  cursor: pointer;
  transition:
    color var(--transition-fast),
    transform var(--transition-fast);
}

.social-links a:hover,
.social-links button:hover {
  color: var(--color-accent);
  transform: translateY(-2px);
}

.social-links button:disabled {
  cursor: wait;
  opacity: 0.5;
}

.random-icon {
  fill: currentColor;
  stroke-width: 0;
}

:global(html[data-theme="dark"]) .github-icon {
  filter: invert(1);
}
</style>
