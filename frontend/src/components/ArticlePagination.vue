<script setup lang="ts">
const props = defineProps<{
  currentPage: number;
  totalPages: number;
  loading: boolean;
}>();

const emit = defineEmits<{
  change: [page: number];
}>();

// 只允许请求有效页码，加载时忽略重复操作。
function changePage(page: number): void {
  if (
    props.loading
    || page < 1
    || page > props.totalPages
    || page === props.currentPage
  ) {
    return;
  }

  emit("change", page);
}
</script>

<template>
  <nav
    v-if="totalPages > 1"
    class="pagination"
    aria-label="文章分页"
  >
    <button
      type="button"
      :disabled="currentPage <= 1 || loading"
      @click="changePage(currentPage - 1)"
    >
      ← 上一页
    </button>

    <span class="page-info" aria-live="polite">
      第 {{ currentPage }} / {{ totalPages }} 页
    </span>

    <button
      type="button"
      :disabled="currentPage >= totalPages || loading"
      @click="changePage(currentPage + 1)"
    >
      下一页 →
    </button>
  </nav>
</template>

<style scoped>
.pagination {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 16px;
  margin-top: 28px;
}

button {
  min-height: 42px;
  padding: 8px 16px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  color: var(--color-text);
  background: var(--color-surface);
  cursor: pointer;
  transition:
    color var(--transition-fast),
    border-color var(--transition-fast),
    background-color var(--transition-fast);
}

button:first-child {
  justify-self: start;
}

button:last-child {
  justify-self: end;
}

button:hover:not(:disabled) {
  border-color: var(--color-accent);
  color: var(--color-accent);
  background: var(--color-surface-hover);
}

button:disabled {
  cursor: not-allowed;
  opacity: 0.45;
}

.page-info {
  color: var(--color-text-secondary);
  font-size: 14px;
  white-space: nowrap;
}

@media (max-width: 520px) {
  .pagination {
    grid-template-columns: 1fr 1fr;
  }

  .page-info {
    grid-column: 1 / -1;
    grid-row: 1;
    justify-self: center;
  }
}
</style>
