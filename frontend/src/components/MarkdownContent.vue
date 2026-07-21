<script setup lang="ts">
import hljs from "highlight.js/lib/core";
import bash from "highlight.js/lib/languages/bash";
import css from "highlight.js/lib/languages/css";
import javascript from "highlight.js/lib/languages/javascript";
import json from "highlight.js/lib/languages/json";
import python from "highlight.js/lib/languages/python";
import typescript from "highlight.js/lib/languages/typescript";
import xml from "highlight.js/lib/languages/xml";
import "highlight.js/styles/github-dark.css";
import { computed, nextTick, onMounted, ref, watch } from "vue";

import type { ArticleHeading } from "../types/article";
import { renderSafeMarkdown } from "../utils/markdown";

// 只注册博客常用语言，避免把整个高亮语言包发送给浏览器。
hljs.registerLanguage("bash", bash);
hljs.registerLanguage("shell", bash);
hljs.registerLanguage("css", css);
hljs.registerLanguage("javascript", javascript);
hljs.registerLanguage("js", javascript);
hljs.registerLanguage("json", json);
hljs.registerLanguage("python", python);
hljs.registerLanguage("py", python);
hljs.registerLanguage("typescript", typescript);
hljs.registerLanguage("ts", typescript);
hljs.registerLanguage("html", xml);
hljs.registerLanguage("xml", xml);

const props = defineProps<{
  content: string;
}>();

const emit = defineEmits<{
  headings: [headings: ArticleHeading[]];
}>();

const contentElement = ref<HTMLElement | null>(null);

// Markdown 转换后统一清理 HTML，防止文章内容注入危险脚本。
const safeHtml = computed(() => {
  return renderSafeMarkdown(props.content);
});

function createHeadingId(text: string, index: number): string {
  const slug = text
    .trim()
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, "-")
    .replace(/^-|-$/g, "");

  return `heading-${slug || index + 1}-${index + 1}`;
}

function enhanceContent(): void {
  if (!contentElement.value) {
    return;
  }

  const headings = Array.from(
    contentElement.value.querySelectorAll<HTMLHeadingElement>("h2, h3"),
  ).map((heading, index): ArticleHeading => {
    const id = createHeadingId(heading.textContent ?? "", index);
    heading.id = id;

    return {
      id,
      text: heading.textContent?.trim() || `章节 ${index + 1}`,
      level: heading.tagName === "H2" ? 2 : 3,
    };
  });

  contentElement.value
    .querySelectorAll<HTMLElement>("pre code:not(.hljs)")
    .forEach((code) => hljs.highlightElement(code));

  emit("headings", headings);
}

watch(safeHtml, () => {
  void nextTick(enhanceContent);
});

onMounted(() => {
  enhanceContent();
});
</script>

<template>
  <!-- safeHtml 已经过 DOMPurify 清理。 -->
  <div ref="contentElement" class="markdown-content" v-html="safeHtml"></div>
</template>

<style scoped>
.markdown-content {
  color: var(--color-text);
  font-size: 17px;
  line-height: 1.9;
}

.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3),
.markdown-content :deep(h4) {
  margin: 2em 0 0.75em;
  color: var(--color-heading);
  line-height: 1.4;
}

.markdown-content :deep(h2),
.markdown-content :deep(h3) {
  scroll-margin-top: 96px;
}

.markdown-content :deep(h1) {
  font-size: 30px;
}

.markdown-content :deep(h2) {
  padding-bottom: 8px;
  border-bottom: 1px solid var(--color-border);
  font-size: 25px;
}

.markdown-content :deep(h3) {
  font-size: 21px;
}

.markdown-content :deep(p),
.markdown-content :deep(ul),
.markdown-content :deep(ol),
.markdown-content :deep(blockquote),
.markdown-content :deep(pre) {
  margin: 1.2em 0;
}

.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  padding-left: 1.6em;
}

.markdown-content :deep(a) {
  color: var(--color-accent);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.markdown-content :deep(blockquote) {
  padding: 4px 0 4px 18px;
  border-left: 4px solid var(--color-accent);
  color: var(--color-text-secondary);
}

.markdown-content :deep(code) {
  padding: 2px 6px;
  border-radius: 5px;
  background: var(--color-surface);
  font-family: Consolas, "Courier New", monospace;
  font-size: 0.9em;
}

.markdown-content :deep(pre) {
  overflow-x: auto;
  padding: 18px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  background: var(--color-surface);
}

.markdown-content :deep(pre code) {
  padding: 0;
  background: transparent;
}

.markdown-content :deep(img) {
  height: auto;
  margin: 28px auto;
  border-radius: var(--radius-small);
}

.markdown-content :deep(hr) {
  margin: 40px 0;
  border: 0;
  border-top: 1px solid var(--color-border);
}

.markdown-content :deep(table) {
  display: block;
  width: 100%;
  margin: 24px 0;
  overflow-x: auto;
  border-collapse: collapse;
}

.markdown-content :deep(th),
.markdown-content :deep(td) {
  padding: 10px 12px;
  border: 1px solid var(--color-border);
  text-align: left;
}
</style>
