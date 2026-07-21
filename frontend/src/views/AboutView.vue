<script setup lang="ts">
import SocialLinks from "../components/SocialLinks.vue";

// 这里集中维护关于页的技术栈，后续增删技术时无需修改模板结构。
const technologies = [
  "Vue 3",
  "TypeScript",
  "Vite",
  "FastAPI",
  "SQLAlchemy",
  "SQLite",
];
</script>

<template>
  <article class="about-page">
    <header class="about-header">
      <p class="section-label">ABOUT</p>
      <h1>关于我与这个博客</h1>
      <p class="lead">你好，我是 Ming。这里是我整理知识、记录实践和持续思考的地方。</p>
    </header>

    <section>
      <h2>为什么创建 InsightBlog</h2>
      <p>
        学习只有经过整理和表达，才更容易真正成为自己的知识。这个博客主要记录开发过程中的实践、
        遇到的问题以及最终的解决思路，也会保存一些值得反复回看的个人思考。
      </p>
    </section>

    <section>
      <h2>博客内容</h2>
      <ul>
        <li>Python、FastAPI 与后端开发实践</li>
        <li>Vue、TypeScript 与前端学习记录</li>
        <li>项目设计、问题排查和开发复盘</li>
        <li>学习方法与个人思考</li>
      </ul>
    </section>

    <section>
      <h2>技术栈</h2>
      <div class="tech-list" aria-label="博客技术栈">
        <span v-for="technology in technologies" :key="technology">
          {{ technology }}
        </span>
      </div>
    </section>

    <section>
      <h2>继续阅读</h2>
      <p>可以从归档、分类或标签开始浏览。如果某篇记录能对你有所帮助，这个博客就有了意义。</p>
      <SocialLinks />
    </section>
  </article>
</template>

<style scoped>
.about-page {
  width: min(var(--article-width), 100%);
  margin: 0 auto;
  padding: 48px 0 88px;
  line-height: 1.9;
}

.about-header {
  margin-bottom: 46px;
  padding-bottom: 34px;
  border-bottom: 1px solid var(--color-border);
}

.section-label {
  margin: 0 0 10px;
  color: var(--color-accent);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

h1,
h2,
p,
ul {
  margin-top: 0;
}

h1 {
  margin-bottom: 16px;
  color: var(--color-heading);
  font-size: clamp(32px, 7vw, 46px);
  line-height: 1.3;
}

.lead {
  margin-bottom: 0;
  color: var(--color-text-secondary);
  font-size: 18px;
}

section + section {
  margin-top: 42px;
}

h2 {
  margin-bottom: 12px;
  color: var(--color-heading);
  font-size: 24px;
}

section p,
li {
  color: var(--color-text-secondary);
}

ul {
  padding-left: 1.4em;
}

.tech-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.tech-list span {
  padding: 6px 12px;
  border: 1px solid var(--color-border);
  border-radius: 999px;
  color: var(--color-text-secondary);
  background: var(--color-surface);
  font-size: 14px;
}

@media (max-width: 640px) {
  .about-page {
    padding-top: 28px;
  }
}
</style>
