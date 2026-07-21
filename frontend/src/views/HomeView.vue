<script setup lang="ts">
import { storeToRefs } from "pinia";
import { onMounted } from "vue";

import ArticleList from "../components/ArticleList.vue";
import ArticlePagination from "../components/ArticlePagination.vue";
import ContentState from "../components/ContentState.vue";
import HeroProfile from "../components/HeroProfile.vue";
import { useBlogStore } from "../stores/blog";

const blogStore = useBlogStore();
const {
  latestArticles,
  articlesLoading,
  articlesError,
  currentPage,
  totalPages,
} = storeToRefs(blogStore);

// 进入首页后读取真实的已发布文章。
onMounted(() => {
  void blogStore.loadLatestArticles();
});

// 翻页成功后回到文章区域，移动端无需手动向上滚动。
async function changePage(page: number): Promise<void> {
  await blogStore.loadLatestArticles(page);

  if (!blogStore.articlesError) {
    document.querySelector(".latest-posts")?.scrollIntoView({
      behavior: "smooth",
      block: "start",
    });
  }
}
</script>

<template>
  <div class="home-page">
    <HeroProfile />

    <section class="latest-posts">
      <div>
        <p class="section-label">LATEST POSTS</p>
        <h2>最新文章</h2>
      </div>

      <div class="posts-content">
        <ContentState
          v-if="articlesLoading"
          title="正在加载文章"
          description="正在从博客 API 获取最新内容。"
          loading
        />

        <ContentState
          v-else-if="articlesError"
          title="暂时无法获取文章"
          :description="articlesError"
        />

        <ContentState
          v-else-if="latestArticles.length === 0"
          title="还没有已发布文章"
          description="文章发布后会出现在这里。"
        />

        <template v-else>
          <ArticleList
            :articles="latestArticles"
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

.posts-content {
  margin: 28px 0 0;
}

.is-loading {
  pointer-events: none;
  opacity: 0.55;
  transition: opacity var(--transition-fast);
}
</style>
