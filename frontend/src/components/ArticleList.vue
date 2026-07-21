<script setup lang="ts">
import type { Article } from "../types/article";
import ArticleCard from "./ArticleCard.vue";

defineProps<{
  articles: Article[];
}>();
</script>

<template>
  <div class="article-list">
    <ArticleCard
      v-for="article in articles"
      :key="article.id"
      :article="article"
    />
  </div>
</template>

<style scoped>
.article-list {
  display: grid;
  gap: 24px;
}
</style>
