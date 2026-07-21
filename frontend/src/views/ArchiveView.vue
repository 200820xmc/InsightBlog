<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { getArchiveArticles } from "../api/archive";
import ContentState from "../components/ContentState.vue";
import type { ArchiveArticle } from "../types/archive";

interface ArchiveMonth {
  key: string;
  label: string;
  articles: ArchiveArticle[];
}

interface ArchiveYear {
  year: string;
  months: ArchiveMonth[];
}

const articles = ref<ArchiveArticle[]>([]);
const loading = ref(false);
const error = ref<string | null>(null);

function articleDate(article: ArchiveArticle): Date {
  return new Date(article.published_at ?? article.created_at);
}

const archiveGroups = computed<ArchiveYear[]>(() => {
  const years = new Map<string, Map<string, ArchiveMonth>>();

  for (const article of articles.value) {
    const date = articleDate(article);
    const validDate = Number.isNaN(date.getTime()) ? new Date(0) : date;
    const year = String(validDate.getFullYear());
    const monthKey = `${year}-${String(validDate.getMonth() + 1).padStart(2, "0")}`;
    const monthLabel = new Intl.DateTimeFormat("zh-CN", {
      month: "long",
    }).format(validDate);

    if (!years.has(year)) {
      years.set(year, new Map());
    }

    const months = years.get(year)!;
    if (!months.has(monthKey)) {
      months.set(monthKey, {
        key: monthKey,
        label: monthLabel,
        articles: [],
      });
    }

    months.get(monthKey)!.articles.push(article);
  }

  return Array.from(years, ([year, months]) => ({
    year,
    months: Array.from(months.values()),
  }));
});

function formatDay(article: ArchiveArticle): string {
  const date = articleDate(article);
  return Number.isNaN(date.getTime())
    ? "--"
    : String(date.getDate()).padStart(2, "0");
}

async function loadArchive(): Promise<void> {
  loading.value = true;
  error.value = null;

  try {
    articles.value = await getArchiveArticles();
  } catch {
    error.value = "文章归档暂时无法加载，请确认博客服务已经启动。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadArchive();
});
</script>

<template>
  <section class="archive-page">
    <header class="page-header">
      <p class="section-label">ARCHIVES</p>
      <h1>文章归档</h1>
      <p>按时间回顾已经发布的 {{ articles.length }} 篇文章。</p>
    </header>

    <ContentState
      v-if="loading"
      title="正在加载归档"
      description="正在整理文章时间线。"
      loading
    />
    <ContentState
      v-else-if="error"
      title="归档加载失败"
      :description="error"
    />
    <ContentState
      v-else-if="articles.length === 0"
      title="归档还是空的"
      description="发布第一篇文章后，时间线会显示在这里。"
    />

    <div v-else class="archive-timeline">
      <section v-for="group in archiveGroups" :key="group.year" class="year-group">
        <h2>{{ group.year }}</h2>

        <div v-for="month in group.months" :key="month.key" class="month-group">
          <h3>{{ month.label }}</h3>
          <ul>
            <li v-for="article in month.articles" :key="article.id">
              <time :datetime="article.published_at ?? article.created_at">
                {{ formatDay(article) }}
              </time>
              <RouterLink :to="`/articles/${article.slug}`">
                {{ article.title }}
              </RouterLink>
              <span v-if="article.category" class="category">
                {{ article.category.name }}
              </span>
            </li>
          </ul>
        </div>
      </section>
    </div>
  </section>
</template>

<style scoped>
.archive-page {
  padding: 48px 0 88px;
}

.page-header {
  margin-bottom: 40px;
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

.archive-timeline {
  display: grid;
  gap: 44px;
}

.year-group h2 {
  margin: 0 0 24px;
  color: var(--color-heading);
  font-size: 32px;
}

.month-group {
  display: grid;
  grid-template-columns: 80px 1fr;
  gap: 18px;
  margin-top: 18px;
}

.month-group h3 {
  margin: 7px 0 0;
  color: var(--color-text-secondary);
  font-size: 15px;
  font-weight: 500;
}

ul {
  margin: 0;
  padding: 0;
  list-style: none;
}

li {
  display: grid;
  grid-template-columns: 30px minmax(0, 1fr) auto;
  align-items: center;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid var(--color-border);
}

li time {
  color: var(--color-text-secondary);
  font-size: 13px;
}

li a {
  color: var(--color-heading);
  transition: color var(--transition-fast);
}

li a:hover {
  color: var(--color-accent);
}

.category {
  color: var(--color-text-secondary);
  font-size: 12px;
}

@media (max-width: 560px) {
  .archive-page {
    padding-top: 28px;
  }

  .month-group {
    grid-template-columns: 1fr;
    gap: 4px;
  }

  li {
    grid-template-columns: 28px 1fr;
  }

  .category {
    display: none;
  }
}
</style>
