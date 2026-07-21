<script setup lang="ts">
import { computed, ref, watch } from "vue";

import { getArticleBySlug } from "../api/articles";
import ContentState from "../components/ContentState.vue";
import MarkdownContent from "../components/MarkdownContent.vue";
import type { Article } from "../types/article";

const props = defineProps<{
  slug: string;
}>();

const article = ref<Article | null>(null);
const loading = ref(false);
const error = ref<string | null>(null);

const publishedDate = computed(() => {
  if (!article.value) {
    return "";
  }

  const source = article.value.published_at ?? article.value.created_at;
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

const readingMinutes = computed(() => {
  const length = article.value?.content.replace(/\s+/g, "").length ?? 0;
  return Math.max(1, Math.ceil(length / 300));
});

async function loadArticle(slug: string): Promise<void> {
  loading.value = true;
  error.value = null;
  article.value = null;

  try {
    article.value = await getArticleBySlug(slug);
  } catch {
    error.value = "文章不存在、尚未发布，或者博客服务暂时不可用。";
  } finally {
    loading.value = false;
  }
}

// 路由参数变化时重新读取，兼容在详情页之间直接跳转。
watch(
  () => props.slug,
  (slug) => {
    void loadArticle(slug);
  },
  { immediate: true },
);
</script>

<template>
  <section class="article-page">
    <ContentState
      v-if="loading"
      title="正在加载文章"
      description="正在获取文章正文。"
      loading
    />

    <div v-else-if="error" class="article-error">
      <ContentState title="无法打开文章" :description="error" />
      <RouterLink class="back-link" to="/">
        ← 返回首页
      </RouterLink>
    </div>

    <article v-else-if="article">
      <RouterLink class="back-link" to="/">
        ← 返回文章列表
      </RouterLink>

      <header class="article-header">
        <h1>{{ article.title }}</h1>

        <div class="article-meta">
          <time :datetime="article.published_at ?? article.created_at">
            {{ publishedDate }}
          </time>
          <span aria-hidden="true">·</span>
          <span>{{ readingMinutes }} 分钟阅读</span>
        </div>

        <div
          v-if="article.category || article.tags.length"
          class="article-taxonomy"
          aria-label="文章分类和标签"
        >
          <span v-if="article.category" class="category">
            {{ article.category.name }}
          </span>
          <span v-for="tag in article.tags" :key="tag.id" class="tag">
            #{{ tag.name }}
          </span>
        </div>
      </header>

      <MarkdownContent :content="article.content" />
    </article>
  </section>
</template>

<style scoped>
.article-page {
  width: min(var(--article-width), 100%);
  margin: 0 auto;
  padding: 48px 0 88px;
}

.back-link {
  display: inline-flex;
  margin-bottom: 30px;
  color: var(--color-text-secondary);
  transition: color var(--transition-fast);
}

.back-link:hover {
  color: var(--color-accent);
}

.article-header {
  margin-bottom: 42px;
  padding-bottom: 30px;
  border-bottom: 1px solid var(--color-border);
}

h1 {
  margin: 0;
  color: var(--color-heading);
  font-size: clamp(32px, 7vw, 46px);
  line-height: 1.25;
  letter-spacing: -0.025em;
}

.article-meta,
.article-taxonomy {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
}

.article-meta {
  gap: 8px;
  margin-top: 18px;
  color: var(--color-text-secondary);
  font-size: 14px;
}

.article-taxonomy {
  gap: 10px;
  margin-top: 18px;
  font-size: 13px;
}

.category {
  padding: 3px 10px;
  border-radius: 999px;
  color: var(--color-background);
  background: var(--color-accent);
}

.tag {
  color: var(--color-text-secondary);
}

.article-error .back-link {
  margin-top: 24px;
}

@media (max-width: 640px) {
  .article-page {
    padding-top: 28px;
  }
}
</style>
