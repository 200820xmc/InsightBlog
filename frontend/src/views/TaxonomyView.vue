<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import { getArticles } from "../api/articles";
import { getCategories } from "../api/categories";
import { getTags } from "../api/tags";
import ArticleList from "../components/ArticleList.vue";
import ArticlePagination from "../components/ArticlePagination.vue";
import ContentState from "../components/ContentState.vue";
import type { Article, ArticleQueryParams } from "../types/article";
import type { Category } from "../types/category";
import type { Tag } from "../types/tag";

type TaxonomyKind = "category" | "tag";
type TaxonomyItem = Category | Tag;

const props = defineProps<{
  kind: TaxonomyKind;
}>();

const route = useRoute();
const router = useRouter();

const items = ref<TaxonomyItem[]>([]);
const selectedItem = ref<TaxonomyItem | null>(null);
const articles = ref<Article[]>([]);
const itemsLoading = ref(false);
const articlesLoading = ref(false);
const itemsError = ref<string | null>(null);
const articlesError = ref<string | null>(null);
const currentPage = ref(1);
const totalPages = ref(1);
const totalArticles = ref(0);

let requestId = 0;

const pageTitle = computed(() => props.kind === "category" ? "文章分类" : "文章标签");
const pageLabel = computed(() => props.kind === "category" ? "CATEGORIES" : "TAGS");
const itemLabel = computed(() => props.kind === "category" ? "分类" : "标签");
const queryKey = computed(() => props.kind === "category" ? "category" : "tag");
const routeName = computed(() => props.kind === "category" ? "categories" : "tags");

function readQueryValue(value: unknown): string {
  return typeof value === "string" ? value.trim() : "";
}

function readPageValue(value: unknown): number {
  const page = Number.parseInt(readQueryValue(value), 10);
  return Number.isFinite(page) && page > 0 ? page : 1;
}

async function loadItems(): Promise<void> {
  itemsLoading.value = true;
  itemsError.value = null;

  try {
    items.value = props.kind === "category"
      ? await getCategories()
      : await getTags();
  } catch {
    itemsError.value = `${itemLabel.value}暂时无法加载，请确认博客服务已经启动。`;
  } finally {
    itemsLoading.value = false;
  }
}

async function loadFilteredArticles(slug: string, page: number): Promise<void> {
  const item = items.value.find((candidate) => candidate.slug === slug);
  const currentRequestId = ++requestId;

  if (!slug) {
    articlesLoading.value = false;
    selectedItem.value = null;
    articles.value = [];
    articlesError.value = null;
    totalArticles.value = 0;
    currentPage.value = 1;
    totalPages.value = 1;
    return;
  }

  if (!item) {
    articlesLoading.value = false;
    selectedItem.value = null;
    articles.value = [];
    articlesError.value = `指定的${itemLabel.value}不存在。`;
    return;
  }

  const filter: ArticleQueryParams = props.kind === "category"
    ? { category_id: item.id }
    : { tag_id: item.id };

  selectedItem.value = item;
  articlesLoading.value = true;
  articlesError.value = null;

  try {
    const result = await getArticles({
      ...filter,
      page,
      page_size: 5,
      status: "published",
    });

    // 忽略已经被新筛选请求替代的旧响应。
    if (currentRequestId !== requestId) {
      return;
    }

    articles.value = result.items;
    currentPage.value = result.page;
    totalPages.value = Math.max(1, result.pages);
    totalArticles.value = result.total;
  } catch {
    if (currentRequestId === requestId) {
      articles.value = [];
      articlesError.value = "筛选文章失败，请稍后重试。";
    }
  } finally {
    if (currentRequestId === requestId) {
      articlesLoading.value = false;
    }
  }
}

function selectItem(item: TaxonomyItem): void {
  void router.push({
    name: routeName.value,
    query: { [queryKey.value]: item.slug },
  });
}

function changePage(page: number): void {
  if (!selectedItem.value) {
    return;
  }

  void router.push({
    name: routeName.value,
    query: {
      [queryKey.value]: selectedItem.value.slug,
      ...(page > 1 ? { page: String(page) } : {}),
    },
  });
}

// 类型切换时重新获取分类或标签，组件也可安全复用。
watch(
  () => props.kind,
  () => {
    // 切换页面类型时让尚未完成的旧请求失效。
    requestId += 1;
    items.value = [];
    selectedItem.value = null;
    articles.value = [];
    articlesLoading.value = false;
    articlesError.value = null;
    totalArticles.value = 0;
    currentPage.value = 1;
    totalPages.value = 1;
    void loadItems();
  },
  { immediate: true },
);

// 分类/标签列表加载完成或 URL 变化时刷新筛选结果。
watch(
  () => [
    items.value.length,
    route.query[queryKey.value],
    route.query.page,
  ] as const,
  ([itemCount, selectedSlug, queryPage]) => {
    if (itemCount === 0) {
      return;
    }

    void loadFilteredArticles(
      readQueryValue(selectedSlug),
      readPageValue(queryPage),
    );
  },
);
</script>

<template>
  <section class="taxonomy-page">
    <header class="page-header">
      <p class="section-label">{{ pageLabel }}</p>
      <h1>{{ pageTitle }}</h1>
      <p>选择一个{{ itemLabel }}，查看其中已经发布的文章。</p>
    </header>

    <ContentState
      v-if="itemsLoading"
      :title="`正在加载${itemLabel}`"
      description="正在获取博客内容索引。"
      loading
    />

    <ContentState
      v-else-if="itemsError"
      :title="`${itemLabel}加载失败`"
      :description="itemsError"
    />

    <ContentState
      v-else-if="items.length === 0"
      :title="`还没有${itemLabel}`"
      :description="`创建${itemLabel}后会显示在这里。`"
    />

    <template v-else>
      <div class="taxonomy-list" :aria-label="`全部${itemLabel}`">
        <button
          v-for="item in items"
          :key="item.id"
          type="button"
          :class="{ active: selectedItem?.id === item.id }"
          :aria-pressed="selectedItem?.id === item.id"
          @click="selectItem(item)"
        >
          <span v-if="kind === 'tag'">#</span>{{ item.name }}
        </button>
      </div>

      <div class="article-results">
        <ContentState
          v-if="articlesLoading && articles.length === 0"
          title="正在加载文章"
          :description="`正在获取“${selectedItem?.name ?? ''}”中的文章。`"
          loading
        />

        <ContentState
          v-else-if="articlesError"
          title="无法显示文章"
          :description="articlesError"
        />

        <ContentState
          v-else-if="!selectedItem"
          :title="`请选择一个${itemLabel}`"
          :description="`点击上方${itemLabel}即可查看相关文章。`"
        />

        <ContentState
          v-else-if="articles.length === 0"
          title="这里还没有已发布文章"
          :description="`“${selectedItem.name}”暂时没有公开文章。`"
        />

        <template v-else>
          <p class="result-summary">
            “{{ selectedItem.name }}”下共有 {{ totalArticles }} 篇文章
          </p>
          <ArticleList
            :articles="articles"
            :class="{ 'is-loading': articlesLoading }"
          />
          <ArticlePagination
            :current-page="currentPage"
            :total-pages="totalPages"
            :loading="articlesLoading"
            @change="changePage"
          />
        </template>
      </div>
    </template>
  </section>
</template>

<style scoped>
.taxonomy-page {
  padding: 48px 0 88px;
}

.page-header {
  margin-bottom: 30px;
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

.taxonomy-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.taxonomy-list button {
  padding: 8px 14px;
  border: 1px solid var(--color-border);
  border-radius: 999px;
  color: var(--color-text-secondary);
  background: var(--color-surface);
  cursor: pointer;
  transition:
    color var(--transition-fast),
    border-color var(--transition-fast),
    background-color var(--transition-fast);
}

.taxonomy-list button:hover,
.taxonomy-list button.active {
  border-color: var(--color-accent);
  color: var(--color-background);
  background: var(--color-accent);
}

.article-results {
  margin-top: 32px;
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

@media (max-width: 640px) {
  .taxonomy-page {
    padding-top: 28px;
  }
}
</style>
