<script setup lang="ts">
import { apiBaseUrl } from "../api/request";

const currentYear = new Date().getFullYear();
const rssUrl = `${apiBaseUrl}/rss.xml`;
</script>

<template>
  <footer class="site-footer">
    <p>
      © {{ currentYear }} InsightBlog · Powered by FastAPI & Vue 3
    </p>
    <p class="footer-quote">
      认真记录，持续构建 · <a :href="rssUrl" target="_blank" rel="noreferrer">RSS</a>
    </p>
  </footer>
</template>

<style scoped>
.site-footer {
  width: min(var(--content-width), calc(100% - 40px));
  margin: 0 auto;
  padding: 36px 24px 44px;
  border-top: 1px solid var(--color-border);
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.8;
  text-align: center;
}

.site-footer p {
  margin: 0;
}

.footer-quote {
  margin-top: 4px !important;
}

a:hover {
  color: var(--color-accent);
}
</style>
