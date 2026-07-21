<script setup lang="ts">
import { ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import { getArticles } from "../api/articles";
import ArticleList from "../components/ArticleList.vue";
import ArticlePagination from "../components/ArticlePagination.vue";
import ContentState from "../components/ContentState.vue";
import type { Article } from "../types/article";

const route = useRoute();
const router = useRouter();

const keywordInput = ref("");
const activeKeyword = ref("");
const articles = ref<Article[]>([]);
const loading = ref(false);
const error = ref<string | null>(null);
const currentPage = ref(1);
const totalPages = ref(1);
const totalArticles = ref(0);
const searched = ref(false);

let requestId = 0;

function readQueryValue(value: unknown): string {
  return typeof value === "string" ? value.trim() : "";
}

function readPageValue(value: unknown): number {
  const page = Number.parseInt(readQueryValue(value), 10);
  return Number.isFinite(page) && page > 0 ? page : 1;
}

async function searchArticles(keyword: string, page: number): Promise<void> {
  const currentRequestId = ++requestId;

  if (!keyword) {
    loading.value = false;
    activeKeyword.value = "";
    articles.value = [];
    searched.value = false;
    error.value = null;
    totalArticles.value = 0;
    totalPages.value = 1;
    currentPage.value = 1;
    return;
  }

  if (keyword !== activeKeyword.value) {
    // 新关键词不暂时展示上一次搜索的文章，避免结果与标题不一致。
    articles.value = [];
    totalArticles.value = 0;
  }

  loading.value = true;
  error.value = null;
  activeKeyword.value = keyword;
  searched.value = true;

  try {
    const result = await getArticles({
      keyword,
      page,
      page_size: 5,
      status: "published",
    });

    // 只采用最后一次搜索结果，避免快速输入时旧请求覆盖新结果。
    if (currentRequestId !== requestId) {
      return;
    }

    articles.value = result.items;
    currentPage.value = result.page;
    totalPages.value = Math.max(1, result.pages);
    totalArticles.value = result.total;
  } catch {
    if (currentRequestId === requestId) {
      error.value = "搜索暂时不可用，请确认博客服务已经启动。";
      articles.value = [];
    }
  } finally {
    if (currentRequestId === requestId) {
      loading.value = false;
    }
  }
}

function submitSearch(): void {
  const keyword = keywordInput.value.trim();

  if (!keyword) {
    void router.push({ name: "search" });
    return;
  }

  // 搜索词写入 URL，刷新页面或分享链接后仍可恢复结果。
  if (keyword === activeKeyword.value && currentPage.value === 1) {
    void searchArticles(keyword, 1);
    return;
  }

  void router.push({
    name: "search",
    query: { q: keyword },
  });
}

function changePage(page: number): void {
  void router.push({
    name: "search",
    query: {
      q: activeKeyword.value,
      ...(page > 1 ? { page: String(page) } : {}),
    },
  });
}

// URL 是搜索状态的唯一来源，支持浏览器前进和后退。
watch(
  () => [route.query.q, route.query.page] as const,
  ([queryKeyword, queryPage]) => {
    const keyword = readQueryValue(queryKeyword);
    const page = readPageValue(queryPage);

    keywordInput.value = keyword;
    void searchArticles(keyword, page);
  },
  { immediate: true },
);
</script>

<template>
  <section class="search-page">
    <header class="page-header">
      <p class="section-label">SEARCH</p>
      <h1>搜索文章</h1>
      <p>输入标题关键词，查找已经发布的文章。</p>
    </header>

    <form class="search-form" role="search" @submit.prevent="submitSearch">
      <label class="sr-only" for="article-keyword">文章标题关键词</label>
      <input
        id="article-keyword"
        v-model="keywordInput"
        type="search"
        maxlength="200"
        placeholder="例如：FastAPI、Vue、Python"
        autocomplete="off"
      />
      <button type="submit" :disabled="loading">
        搜索
      </button>
    </form>

    <div class="search-results">
      <ContentState
        v-if="loading && articles.length === 0"
        title="正在搜索"
        :description="`正在查找与“${activeKeyword}”相关的文章。`"
        loading
      />

      <ContentState
        v-else-if="error"
        title="搜索失败"
        :description="error"
      />

      <ContentState
        v-else-if="!searched"
        title="等待搜索"
        description="在上方输入一个关键词开始查找。"
      />

      <ContentState
        v-else-if="articles.length === 0"
        title="没有找到相关文章"
        :description="`没有标题包含“${activeKeyword}”的已发布文章。`"
      />

      <template v-else>
        <p class="result-summary">
          找到 {{ totalArticles }} 篇与“{{ activeKeyword }}”相关的文章
        </p>
        <ArticleList
          :articles="articles"
          :class="{ 'is-loading': loading }"
        />
        <ArticlePagination
          :current-page="currentPage"
          :total-pages="totalPages"
          :loading="loading"
          @change="changePage"
        />
      </template>
    </div>
  </section>
</template>

<style scoped>
.search-page {
  padding: 48px 0 88px;
}

.page-header h1,
.page-header p {
  margin: 0;
}

.section-label {
  margin-bottom: 10px !important;
  color: var(--color-accent);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

.page-header h1 {
  color: var(--color-heading);
  font-size: clamp(30px, 6vw, 40px);
}

.page-header h1 + p {
  margin-top: 14px;
  color: var(--color-text-secondary);
}

.search-form {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 12px;
  margin-top: 32px;
}

input {
  width: 100%;
  min-width: 0;
  padding: 13px 16px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  outline: none;
  color: var(--color-text);
  background: var(--color-surface);
  transition: border-color var(--transition-fast);
}

input:focus {
  border-color: var(--color-accent);
}

.search-form button {
  min-width: 88px;
  padding: 0 18px;
  border-radius: var(--radius-small);
  color: var(--color-background);
  background: var(--color-accent);
  cursor: pointer;
  font-weight: 700;
  transition: background-color var(--transition-fast);
}

.search-form button:hover:not(:disabled) {
  background: var(--color-accent-hover);
}

.search-form button:disabled {
  cursor: wait;
  opacity: 0.6;
}

.search-results {
  margin-top: 34px;
}

.result-summary {
  margin: 0 0 18px;
  color: var(--color-text-secondary);
  font-size: 14px;
}

.is-loading {
  pointer-events: none;
  opacity: 0.55;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

@media (max-width: 520px) {
  .search-page {
    padding-top: 28px;
  }

  .search-form {
    grid-template-columns: 1fr;
  }

  .search-form button {
    min-height: 44px;
  }
}
</style>
