import { defineStore } from "pinia";
import { ref } from "vue";

import { getArticles } from "../api/articles";
import { getCategories } from "../api/categories";
import { getTags } from "../api/tags";
import type { Article } from "../types/article";

export const useBlogStore = defineStore("blog", () => {
  const articleCount = ref<number | null>(null);
  const categoryCount = ref<number | null>(null);
  const tagCount = ref<number | null>(null);

  const statsLoading = ref(false);
  const statsLoaded = ref(false);
  const statsError = ref<string | null>(null);

  const latestArticles = ref<Article[]>([]);
  const articlesLoading = ref(false);
  const articlesLoaded = ref(false);
  const articlesError = ref<string | null>(null);
  const currentPage = ref(1);
  const totalPages = ref(1);
  const totalArticles = ref(0);

  /**
   * 并行读取公开文章、分类和标签数量。
   * 首页只请求一条文章，因为这里只需要 total。
   */
  async function loadBlogStats(force = false): Promise<void> {
    if ((statsLoaded.value && !force) || statsLoading.value) {
      return;
    }

    statsLoading.value = true;
    statsError.value = null;

    try {
      const [articleResult, categories, tags] = await Promise.all([
        getArticles({
          page: 1,
          page_size: 1,
          status: "published",
        }),
        getCategories(),
        getTags(),
      ]);

      articleCount.value = articleResult.total;
      categoryCount.value = categories.length;
      tagCount.value = tags.length;
      statsLoaded.value = true;
    } catch {
      // 接口不可用时保持占位符，不阻塞博客页面本身。
      statsError.value = "博客统计暂时无法加载";
    } finally {
      statsLoading.value = false;
    }
  }

  /**
   * 首页只展示最近发布的五篇文章。
   * 独立维护加载状态，避免统计接口失败时影响文章列表。
   */
  async function loadLatestArticles(
    page = 1,
    force = false,
  ): Promise<void> {
    const requestedPage = Math.max(1, Math.trunc(page));

    if (
      (articlesLoaded.value && currentPage.value === requestedPage && !force)
      || articlesLoading.value
    ) {
      return;
    }

    articlesLoading.value = true;
    articlesError.value = null;

    try {
      const result = await getArticles({
        page: requestedPage,
        page_size: 5,
        status: "published",
      });

      latestArticles.value = result.items;
      currentPage.value = result.page;
      totalPages.value = Math.max(1, result.pages);
      totalArticles.value = result.total;
      articlesLoaded.value = true;
    } catch {
      articlesError.value = "文章暂时无法加载，请确认 FastAPI 服务已经启动。";
    } finally {
      articlesLoading.value = false;
    }
  }

  return {
    articleCount,
    categoryCount,
    tagCount,
    statsLoading,
    statsLoaded,
    statsError,
    loadBlogStats,
    latestArticles,
    articlesLoading,
    articlesLoaded,
    articlesError,
    currentPage,
    totalPages,
    totalArticles,
    loadLatestArticles,
  };
});
