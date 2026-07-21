<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(defineProps<{
  articleCount?: number | null;
  categoryCount?: number | null;
  tagCount?: number | null;
}>(), {
  articleCount: null,
  categoryCount: null,
  tagCount: null,
});

// 项目开始日期用于计算博客运行天数。
const projectStartedAt = new Date("2026-07-21T00:00:00+08:00");

const runningDays = computed(() => {
  const elapsed = Date.now() - projectStartedAt.getTime();
  return Math.max(1, Math.floor(elapsed / 86_400_000) + 1);
});

const formatCount = (value: number | null): string => (
  value === null ? "—" : String(value)
);
</script>

<template>
  <dl class="blog-stats">
    <div>
      <dt>{{ runningDays }}</dt>
      <dd>运行天数</dd>
    </div>
    <div>
      <dt>{{ formatCount(props.articleCount) }}</dt>
      <dd>文章</dd>
    </div>
    <div>
      <dt>{{ formatCount(props.categoryCount) }}</dt>
      <dd>分类</dd>
    </div>
    <div>
      <dt>{{ formatCount(props.tagCount) }}</dt>
      <dd>标签</dd>
    </div>
  </dl>
</template>

<style scoped>
.blog-stats {
  display: grid;
  min-width: 210px;
  margin: 0;
  grid-template-columns: repeat(2, minmax(82px, 1fr));
  gap: 14px;
}

.blog-stats div {
  padding: 14px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  background: color-mix(in srgb, var(--color-surface) 78%, transparent);
}

dt {
  color: var(--color-heading);
  font-family: ui-monospace, monospace;
  font-size: 20px;
  font-weight: 700;
}

dd {
  margin: 5px 0 0;
  color: var(--color-text-secondary);
  font-size: 12px;
}
</style>
