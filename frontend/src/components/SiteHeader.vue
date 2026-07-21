<script setup lang="ts">
import ThemeToggle from "./ThemeToggle.vue";

// 公开博客的主导航，后续页面会逐步替换占位内容。
const navigationItems = [
  { label: "首页", to: "/" },
  { label: "搜索", to: "/search" },
  { label: "归档", to: "/archives" },
  { label: "分类", to: "/categories" },
  { label: "标签", to: "/tags" },
  { label: "关于", to: "/about" },
];
</script>

<template>
  <header class="site-header">
    <div class="header-inner">
      <div class="brand-area">
        <RouterLink class="site-brand" to="/" aria-label="返回 InsightBlog 首页">
          <span class="brand-mark" aria-hidden="true">I</span>
          <span>InsightBlog</span>
        </RouterLink>

        <ThemeToggle />
      </div>

      <nav class="site-nav" aria-label="主导航">
        <RouterLink
          v-for="item in navigationItems"
          :key="item.to"
          :to="item.to"
        >
          {{ item.label }}
        </RouterLink>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.site-header {
  position: sticky;
  z-index: 20;
  top: 0;
  border-bottom: 1px solid transparent;
  background: color-mix(in srgb, var(--color-background) 88%, transparent);
  backdrop-filter: blur(14px);
}

.header-inner {
  display: flex;
  width: min(var(--content-width), calc(100% - 40px));
  min-height: 72px;
  margin: 0 auto;
  padding: 0 24px;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}

.brand-area,
.site-brand,
.site-nav {
  display: flex;
  align-items: center;
}

.brand-area {
  gap: 8px;
}

.site-brand {
  gap: 10px;
  color: var(--color-heading);
  font-size: 19px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.brand-mark {
  display: grid;
  width: 30px;
  height: 30px;
  place-items: center;
  border-radius: 4px;
  color: #1d1e20;
  background: var(--color-accent);
  font-family: ui-monospace, monospace;
  font-weight: 800;
}

.site-nav {
  gap: 22px;
  color: var(--color-text-secondary);
  font-size: 15px;
}

.site-nav a {
  position: relative;
  padding: 8px 0;
  transition: color var(--transition-fast);
}

.site-nav a::after {
  position: absolute;
  right: 0;
  bottom: 2px;
  left: 0;
  height: 2px;
  border-radius: 999px;
  background: var(--color-accent);
  content: "";
  opacity: 0;
  transform: scaleX(0.4);
  transition:
    opacity var(--transition-fast),
    transform var(--transition-fast);
}

.site-nav a:hover,
.site-nav a.router-link-exact-active {
  color: var(--color-heading);
}

.site-nav a.router-link-exact-active::after {
  opacity: 1;
  transform: scaleX(1);
}

@media (max-width: 680px) {
  .header-inner {
    width: 100%;
    min-height: auto;
    padding: 14px 20px 12px;
    flex-wrap: wrap;
  }

  .brand-area {
    width: 100%;
    justify-content: space-between;
  }

  .site-nav {
    width: 100%;
    padding-bottom: 2px;
    justify-content: space-between;
    gap: 14px;
    overflow-x: auto;
    white-space: nowrap;
  }
}
</style>
