<script setup lang="ts">
import type { ArticleHeading } from "../types/article";

defineProps<{
  headings: ArticleHeading[];
}>();
</script>

<template>
  <nav v-if="headings.length" class="toc" aria-label="文章目录">
    <p>文章目录</p>
    <ol>
      <li
        v-for="heading in headings"
        :key="heading.id"
        :class="`level-${heading.level}`"
      >
        <a :href="`#${heading.id}`">{{ heading.text }}</a>
      </li>
    </ol>
  </nav>
</template>

<style scoped>
.toc {
  margin: 0 0 38px;
  padding: 20px 22px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  background: var(--color-surface);
}

.toc p {
  margin: 0 0 10px;
  color: var(--color-heading);
  font-weight: 700;
}

ol {
  margin: 0;
  padding-left: 1.3em;
}

li {
  margin-top: 7px;
  color: var(--color-text-secondary);
}

.level-3 {
  margin-left: 18px;
  font-size: 14px;
}

a {
  transition: color var(--transition-fast);
}

a:hover {
  color: var(--color-accent);
}
</style>
