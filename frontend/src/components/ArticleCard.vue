<script setup lang="ts">
import { computed } from "vue";

import type { Article } from "../types/article";

const props = defineProps<{
  article: Article;
}>();

// 移除常见 Markdown 标记，让首页摘要保持简洁。
const excerpt = computed(() => {
  const plainText = props.article.content
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/!\[[^\]]*\]\([^)]*\)/g, " ")
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/[#>*_~-]/g, " ")
    .replace(/\s+/g, " ")
    .trim();

  return plainText.length > 150
    ? `${plainText.slice(0, 150).trim()}…`
    : plainText || "这篇文章暂时没有摘要。";
});

// 中文按字符、英文按单词粗略估算，阅读速度取每分钟 300 字。
const readingMinutes = computed(() => {
  const text = props.article.content.replace(/\s+/g, "");
  return Math.max(1, Math.ceil(text.length / 300));
});

const publishedDate = computed(() => {
  const source = props.article.published_at ?? props.article.created_at;
  const date = new Date(source);

  if (Number.isNaN(date.getTime())) {
    return "日期未知";
  }

  return new Intl.DateTimeFormat("zh-CN", {
    year: "numeric",
    month: "long",
    day: "numeric",
  }).format(date);
});
</script>

<template>
  <article class="article-card">
    <RouterLink
      class="article-content"
      :to="`/articles/${article.slug}`"
      :aria-label="`阅读文章：${article.title}`"
    >
      <div class="article-meta">
        <time :datetime="article.published_at ?? article.created_at">
          {{ publishedDate }}
        </time>
        <span aria-hidden="true">·</span>
        <span>{{ readingMinutes }} 分钟阅读</span>
      </div>

      <h3>{{ article.title }}</h3>
      <p class="article-excerpt">{{ excerpt }}</p>

    </RouterLink>

    <div
      v-if="article.category || article.tags.length"
      class="article-taxonomy"
      aria-label="文章分类和标签"
    >
      <RouterLink
        v-if="article.category"
        class="category"
        :to="{ name: 'categories', query: { category: article.category.slug } }"
      >
        {{ article.category.name }}
      </RouterLink>
      <RouterLink
        v-for="tag in article.tags"
        :key="tag.id"
        class="tag"
        :to="{ name: 'tags', query: { tag: tag.slug } }"
      >
        #{{ tag.name }}
      </RouterLink>
    </div>
  </article>
</template>

<style scoped>
.article-card {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  background: var(--color-surface);
  transition:
    transform var(--transition-fast),
    border-color var(--transition-fast),
    background-color var(--transition-fast);
}

.article-card:hover {
  border-color: var(--color-accent);
  background: var(--color-surface-hover);
  transform: translateY(-3px);
}

.article-content {
  display: block;
  padding: 28px 28px 0;
}

.article-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  color: var(--color-text-secondary);
  font-size: 13px;
}

h3 {
  margin: 12px 0 10px;
  color: var(--color-heading);
  font-size: clamp(21px, 4vw, 25px);
  line-height: 1.35;
}

.article-excerpt {
  display: -webkit-box;
  margin: 0;
  overflow: hidden;
  color: var(--color-text-secondary);
  line-height: 1.75;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
}

.article-taxonomy {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 18px 28px 28px;
  font-size: 13px;
}

.category,
.tag {
  border-radius: 999px;
}

.category {
  padding: 3px 10px;
  color: var(--color-background);
  background: var(--color-accent);
}

.tag {
  padding: 3px 4px;
  color: var(--color-text-secondary);
}

.category:hover,
.tag:hover {
  color: var(--color-accent);
}

@media (max-width: 560px) {
  .article-content {
    padding: 22px 22px 0;
  }

  .article-taxonomy {
    padding: 16px 22px 22px;
  }
}
</style>
