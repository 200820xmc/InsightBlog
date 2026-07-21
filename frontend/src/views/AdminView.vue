<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import {
  createAdminCategory,
  createAdminTag,
  deleteAdminArticle,
  deleteAdminCategory,
  deleteAdminComment,
  deleteAdminTag,
  getAdminAnalytics,
  getAdminArticles,
  getAdminComments,
  saveAdminArticle,
} from "../api/admin";
import { getCategories } from "../api/categories";
import { getTags } from "../api/tags";
import MarkdownContent from "../components/MarkdownContent.vue";
import type { AdminAnalytics } from "../types/admin";
import type { Article, ArticleMutation } from "../types/article";
import type { Category } from "../types/category";
import type { BlogComment } from "../types/engagement";
import type { Tag } from "../types/tag";

type AdminSection = "overview" | "articles" | "taxonomy" | "comments";

const storedToken = sessionStorage.getItem("insightblog_admin_token") ?? "";
const tokenInput = ref(storedToken);
const adminToken = ref("");
const section = ref<AdminSection>("overview");
const loading = ref(false);
const error = ref("");
const notice = ref("");

const analytics = ref<AdminAnalytics | null>(null);
const articles = ref<Article[]>([]);
const categories = ref<Category[]>([]);
const tags = ref<Tag[]>([]);
const comments = ref<BlogComment[]>([]);
const editingId = ref<number | undefined>();
const categoryName = ref("");
const tagName = ref("");

const emptyForm = (): ArticleMutation => ({
  title: "",
  slug: "",
  content: "",
  status: "draft",
  category_id: null,
  tag_ids: [],
});
const articleForm = ref<ArticleMutation>(emptyForm());

const maxTraffic = computed(() => Math.max(
  1,
  ...(analytics.value?.trend.map((point) => point.views) ?? [0]),
));
const maxPopularViews = computed(() => Math.max(
  1,
  ...(analytics.value?.popular_articles.map((article) => article.views) ?? [0]),
));

async function loadDashboard(): Promise<void> {
  if (!adminToken.value) return;
  loading.value = true;
  error.value = "";

  try {
    const [analyticsData, articleData, categoryData, tagData, commentData] = await Promise.all([
      getAdminAnalytics(adminToken.value),
      getAdminArticles(adminToken.value),
      getCategories(),
      getTags(),
      getAdminComments(adminToken.value),
    ]);
    analytics.value = analyticsData;
    articles.value = articleData;
    categories.value = categoryData;
    tags.value = tagData;
    comments.value = commentData;
  } catch {
    error.value = "无法进入后台，请检查管理密钥和 FastAPI 服务。";
    adminToken.value = "";
    sessionStorage.removeItem("insightblog_admin_token");
  } finally {
    loading.value = false;
  }
}

async function connectAdmin(): Promise<void> {
  const token = tokenInput.value.trim();
  if (!token) return;
  adminToken.value = token;
  sessionStorage.setItem("insightblog_admin_token", token);
  await loadDashboard();
}

function signOut(): void {
  adminToken.value = "";
  tokenInput.value = "";
  sessionStorage.removeItem("insightblog_admin_token");
}

function editArticle(article: Article): void {
  editingId.value = article.id;
  articleForm.value = {
    title: article.title,
    slug: article.slug,
    content: article.content,
    status: article.status,
    category_id: article.category?.id ?? null,
    tag_ids: article.tags.map((tag) => tag.id),
  };
  section.value = "articles";
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function resetArticleForm(): void {
  editingId.value = undefined;
  articleForm.value = emptyForm();
}

async function saveArticle(): Promise<void> {
  if (!articleForm.value.title.trim() || !articleForm.value.content.trim()) {
    notice.value = "标题和正文不能为空。";
    return;
  }

  loading.value = true;
  try {
    await saveAdminArticle(
      adminToken.value,
      {
        ...articleForm.value,
        slug: articleForm.value.slug?.trim() || undefined,
      },
      editingId.value,
    );
    notice.value = editingId.value ? "文章更新成功。" : "文章创建成功。";
    resetArticleForm();
    await loadDashboard();
  } catch {
    notice.value = "保存失败，请检查标题、Slug、分类和标签。";
  } finally {
    loading.value = false;
  }
}

async function removeArticle(article: Article): Promise<void> {
  if (!window.confirm(`确定删除“${article.title}”吗？此操作无法撤销。`)) return;
  await deleteAdminArticle(adminToken.value, article.id);
  await loadDashboard();
}

async function importMarkdown(event: Event): Promise<void> {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file) return;
  articleForm.value.content = await file.text();
  if (!articleForm.value.title) {
    articleForm.value.title = file.name.replace(/\.(md|markdown)$/i, "");
  }
  input.value = "";
}

async function addCategory(): Promise<void> {
  const name = categoryName.value.trim();
  if (!name) return;
  await createAdminCategory(adminToken.value, name);
  categoryName.value = "";
  categories.value = await getCategories();
}

async function addTag(): Promise<void> {
  const name = tagName.value.trim();
  if (!name) return;
  await createAdminTag(adminToken.value, name);
  tagName.value = "";
  tags.value = await getTags();
}

async function removeCategory(category: Category): Promise<void> {
  if (!window.confirm(`确定删除分类“${category.name}”吗？`)) return;
  await deleteAdminCategory(adminToken.value, category.id);
  categories.value = await getCategories();
}

async function removeTag(tag: Tag): Promise<void> {
  if (!window.confirm(`确定删除标签“${tag.name}”吗？`)) return;
  await deleteAdminTag(adminToken.value, tag.id);
  tags.value = await getTags();
}

async function removeComment(comment: BlogComment): Promise<void> {
  if (!window.confirm(`确定删除 ${comment.visitor_name} 的评论吗？`)) return;
  await deleteAdminComment(adminToken.value, comment.id);
  comments.value = await getAdminComments(adminToken.value);
  analytics.value = await getAdminAnalytics(adminToken.value);
}

onMounted(() => {
  if (storedToken) {
    adminToken.value = storedToken;
    void loadDashboard();
  }
});
</script>

<template>
  <div v-if="!adminToken" class="admin-login">
    <div class="login-card">
      <span class="admin-mark">I</span>
      <p>INSIGHTBLOG ADMIN</p>
      <h1>管理控制台</h1>
      <p class="login-description">使用单作者管理密钥进入，不开放用户注册。</p>
      <form @submit.prevent="connectAdmin">
        <input v-model="tokenInput" type="password" placeholder="输入 ADMIN_TOKEN" autocomplete="current-password" />
        <button type="submit" :disabled="loading">{{ loading ? "验证中…" : "进入后台" }}</button>
      </form>
      <p v-if="error" class="error">{{ error }}</p>
      <RouterLink to="/">← 返回博客</RouterLink>
    </div>
  </div>

  <div v-else class="admin-shell">
    <aside class="admin-sidebar">
      <RouterLink class="admin-brand" to="/">I <span>InsightBlog</span></RouterLink>
      <nav aria-label="后台导航">
        <button :class="{ active: section === 'overview' }" @click="section = 'overview'">数据概览</button>
        <button :class="{ active: section === 'articles' }" @click="section = 'articles'">文章管理</button>
        <button :class="{ active: section === 'taxonomy' }" @click="section = 'taxonomy'">分类标签</button>
        <button :class="{ active: section === 'comments' }" @click="section = 'comments'">评论管理</button>
      </nav>
      <button class="sign-out" @click="signOut">退出管理</button>
    </aside>

    <main class="admin-content">
      <header class="admin-topbar">
        <div>
          <p>WORKSPACE / INSIGHTBLOG</p>
          <h1>{{ { overview: '数据概览', articles: '文章管理', taxonomy: '分类与标签', comments: '评论管理' }[section] }}</h1>
        </div>
        <button @click="loadDashboard">刷新数据</button>
      </header>

      <p v-if="notice" class="notice" aria-live="polite">{{ notice }}</p>

      <template v-if="section === 'overview' && analytics">
        <section class="stat-grid">
          <article><span>累计访问</span><strong>{{ analytics.summary.total_views }}</strong><small>PV（日内去重）</small></article>
          <article><span>今日访问</span><strong>{{ analytics.summary.today_views }}</strong><small>今天产生的阅读</small></article>
          <article><span>独立访客</span><strong>{{ analytics.summary.unique_visitors }}</strong><small>匿名 UV</small></article>
          <article><span>内容互动</span><strong>{{ analytics.summary.total_likes + analytics.summary.total_comments }}</strong><small>{{ analytics.summary.total_likes }} 赞 · {{ analytics.summary.total_comments }} 评论</small></article>
        </section>

        <section class="dashboard-grid">
          <article class="panel traffic-panel">
            <header><div><p>TRAFFIC TREND</p><h2>近 14 天访问趋势</h2></div><span>PV / UV</span></header>
            <div class="bar-chart" aria-label="近十四天访问量柱状图">
              <div v-for="point in analytics.trend" :key="point.date" class="bar-column" :title="`${point.date}：${point.views} PV / ${point.visitors} UV`">
                <div class="bar-track">
                  <span class="uv-bar" :style="{ height: `${Math.max(2, point.visitors / maxTraffic * 100)}%` }"></span>
                  <span class="pv-bar" :style="{ height: `${Math.max(3, point.views / maxTraffic * 100)}%` }"></span>
                </div>
                <small>{{ point.date.slice(5) }}</small>
              </div>
            </div>
          </article>

          <article class="panel popular-panel">
            <header><div><p>CONTENT</p><h2>热门文章分布</h2></div></header>
            <div v-if="analytics.popular_articles.length" class="popular-list">
              <div v-for="article in analytics.popular_articles" :key="article.id">
                <div class="popular-meta"><span>{{ article.title }}</span><strong>{{ article.views }} PV</strong></div>
                <div class="progress"><span :style="{ width: `${article.views / maxPopularViews * 100}%` }"></span></div>
                <small>{{ article.likes }} 赞 · {{ article.comments }} 评论</small>
              </div>
            </div>
            <p v-else class="empty">还没有访问数据。</p>
          </article>
        </section>

        <section class="panel recent-panel">
          <header><div><p>RECENT</p><h2>最近评论</h2></div><button @click="section = 'comments'">查看全部</button></header>
          <div class="comment-table">
            <div v-for="comment in analytics.recent_comments" :key="comment.id">
              <strong>{{ comment.visitor_name }}</strong><span>{{ comment.content }}</span><time>{{ new Date(comment.created_at).toLocaleDateString('zh-CN') }}</time>
            </div>
          </div>
        </section>
      </template>

      <template v-else-if="section === 'articles'">
        <section class="editor-grid">
          <form class="panel article-form" @submit.prevent="saveArticle">
            <header><div><p>EDITOR</p><h2>{{ editingId ? '编辑文章' : '新建文章' }}</h2></div><button v-if="editingId" type="button" @click="resetArticleForm">取消编辑</button></header>
            <label>文章标题<input v-model="articleForm.title" maxlength="200" placeholder="输入文章标题" /></label>
            <label>Slug<input v-model="articleForm.slug" maxlength="220" placeholder="留空将根据标题生成" /></label>
            <div class="form-row">
              <label>状态<select v-model="articleForm.status"><option value="draft">草稿</option><option value="published">发布</option></select></label>
              <label>分类<select v-model="articleForm.category_id"><option :value="null">不设置分类</option><option v-for="category in categories" :key="category.id" :value="category.id">{{ category.name }}</option></select></label>
            </div>
            <fieldset><legend>标签</legend><label v-for="tag in tags" :key="tag.id" class="check-label"><input v-model="articleForm.tag_ids" type="checkbox" :value="tag.id" />{{ tag.name }}</label></fieldset>
            <label>Markdown 正文<textarea v-model="articleForm.content" rows="18" placeholder="使用 Markdown 编写正文"></textarea></label>
            <div class="form-actions"><label class="file-button">导入 .md<input type="file" accept=".md,.markdown,text/markdown" @change="importMarkdown" /></label><button type="submit" :disabled="loading">{{ editingId ? '保存修改' : '创建文章' }}</button></div>
          </form>
          <article class="panel preview-panel"><header><div><p>PREVIEW</p><h2>实时预览</h2></div></header><MarkdownContent v-if="articleForm.content" :content="articleForm.content" /><p v-else class="empty">输入正文后将在这里预览。</p></article>
        </section>

        <section class="panel article-table-panel">
          <header><div><p>CONTENT LIBRARY</p><h2>全部文章</h2></div><span>{{ articles.length }} 篇</span></header>
          <div class="data-table"><div v-for="article in articles" :key="article.id" class="table-row"><div><strong>{{ article.title }}</strong><small>{{ article.slug }}</small></div><span :class="['status', article.status]">{{ article.status === 'published' ? '已发布' : '草稿' }}</span><span>{{ article.category?.name ?? '未分类' }}</span><div class="row-actions"><button @click="editArticle(article)">编辑</button><button class="danger" @click="removeArticle(article)">删除</button></div></div></div>
        </section>
      </template>

      <template v-else-if="section === 'taxonomy'">
        <div class="dashboard-grid">
          <section class="panel taxonomy-panel"><header><div><p>CATEGORIES</p><h2>分类管理</h2></div></header><form @submit.prevent="addCategory"><input v-model="categoryName" placeholder="新分类名称" /><button>添加</button></form><div class="taxonomy-items"><div v-for="category in categories" :key="category.id"><span>{{ category.name }}</span><code>{{ category.slug }}</code><button @click="removeCategory(category)">删除</button></div></div></section>
          <section class="panel taxonomy-panel"><header><div><p>TAGS</p><h2>标签管理</h2></div></header><form @submit.prevent="addTag"><input v-model="tagName" placeholder="新标签名称" /><button>添加</button></form><div class="taxonomy-items"><div v-for="tag in tags" :key="tag.id"><span>#{{ tag.name }}</span><code>{{ tag.slug }}</code><button @click="removeTag(tag)">删除</button></div></div></section>
        </div>
      </template>

      <section v-else class="panel comment-admin">
        <header><div><p>MODERATION</p><h2>全部评论</h2></div><span>{{ comments.length }} 条</span></header>
        <article v-for="comment in comments" :key="comment.id"><div><strong>{{ comment.visitor_name }}</strong><time>{{ new Date(comment.created_at).toLocaleString('zh-CN') }}</time></div><p>{{ comment.content }}</p><footer><span>♥ {{ comment.like_count }}</span><button @click="removeComment(comment)">删除评论</button></footer></article>
        <p v-if="comments.length === 0" class="empty">还没有评论。</p>
      </section>
    </main>
  </div>
</template>

<style scoped>
.admin-login { display: grid; min-height: 100vh; place-items: center; padding: 24px; background: #16181d; }
.login-card { width: min(420px, 100%); padding: 38px; border: 1px solid #30343c; border-radius: 14px; color: #eef0f4; background: #202329; box-shadow: 0 24px 80px rgb(0 0 0 / 30%); }
.admin-mark { display: grid; width: 44px; height: 44px; place-items: center; border-radius: 8px; color: #fff; background: #d96578; font-size: 24px; }
.login-card > p:first-of-type, .panel header p, .admin-topbar p { margin: 20px 0 5px; color: #d96578; font-size: 11px; font-weight: 800; letter-spacing: .14em; }
.login-card h1 { margin: 0; font-size: 32px; }
.login-description { color: #9ca3af; }
.login-card form { display: grid; gap: 12px; margin: 26px 0 18px; }
input, textarea, select { width: 100%; padding: 11px 12px; border: 1px solid #dfe2e7; border-radius: 7px; outline: none; color: #252830; background: #fff; font: inherit; }
input:focus, textarea:focus, select:focus { border-color: #d96578; }
.login-card input { border-color: #3a3f49; color: #eef0f4; background: #181a1f; }
button, .file-button { border: 0; border-radius: 7px; cursor: pointer; font: inherit; }
.login-card button, .form-actions > button, .taxonomy-panel form button { padding: 11px 16px; color: white; background: #d96578; font-weight: 700; }
.error, .notice { color: #d96578; }
.admin-shell { min-height: 100vh; color: #292d35; background: #f3f5f7; }
.admin-sidebar { position: fixed; inset: 0 auto 0 0; display: flex; width: 224px; padding: 24px 18px; flex-direction: column; color: #dfe3ea; background: #1c1f25; }
.admin-brand { display: flex; height: 42px; padding: 0 10px; align-items: center; gap: 12px; color: #fff; font-size: 20px; font-weight: 800; }
.admin-brand::first-letter { color: #e37a8b; }
.admin-sidebar nav { display: grid; gap: 6px; margin-top: 46px; }
.admin-sidebar nav button, .sign-out { padding: 11px 13px; text-align: left; color: #9fa6b2; background: transparent; }
.admin-sidebar nav button:hover, .admin-sidebar nav button.active { color: #fff; background: #2a2e36; }
.sign-out { margin-top: auto; }
.admin-content { width: min(1240px, calc(100% - 224px)); margin-left: 224px; padding: 34px 38px 70px; }
.admin-topbar, .panel > header { display: flex; align-items: center; justify-content: space-between; gap: 18px; }
.admin-topbar { margin-bottom: 28px; }
.admin-topbar p, .panel header p { margin: 0 0 5px; }
.admin-topbar h1, .panel h2 { margin: 0; color: #23262d; }
.admin-topbar > button, .panel header button, .row-actions button, .comment-admin footer button { padding: 8px 11px; color: #59616d; background: #fff; border: 1px solid #dfe2e7; }
.notice { padding: 10px 14px; border-radius: 7px; background: #fff0f3; }
.stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }
.stat-grid article, .panel { border: 1px solid #e2e5e9; border-radius: 11px; background: #fff; box-shadow: 0 3px 14px rgb(25 31 40 / 4%); }
.stat-grid article { display: flex; min-height: 138px; padding: 22px; flex-direction: column; }
.stat-grid span, .stat-grid small { color: #78808b; }
.stat-grid strong { margin: 8px 0 4px; color: #23262d; font-size: 34px; }
.dashboard-grid, .editor-grid { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(320px, .8fr); gap: 20px; margin-top: 20px; }
.panel { padding: 22px; }
.panel header span { color: #89909a; font-size: 13px; }
.bar-chart { display: flex; height: 230px; margin-top: 28px; align-items: end; gap: 8px; }
.bar-column { display: flex; height: 100%; min-width: 0; flex: 1; align-items: center; flex-direction: column; justify-content: end; }
.bar-track { position: relative; display: flex; width: 100%; height: 190px; align-items: end; justify-content: center; gap: 2px; }
.bar-track span { width: 36%; border-radius: 4px 4px 0 0; }
.pv-bar { background: #d96578; }.uv-bar { background: #303640; }
.bar-column small { margin-top: 8px; color: #9aa0aa; font-size: 9px; writing-mode: vertical-rl; }
.popular-list { display: grid; gap: 18px; margin-top: 24px; }
.popular-meta { display: flex; justify-content: space-between; gap: 12px; font-size: 13px; }
.popular-meta span { max-width: 70%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.progress { height: 6px; margin: 7px 0; overflow: hidden; border-radius: 99px; background: #edf0f3; }.progress span { display: block; height: 100%; border-radius: inherit; background: #d96578; }
.popular-list small, .empty { color: #9299a3; }
.recent-panel, .article-table-panel, .comment-admin { margin-top: 20px; }
.comment-table { margin-top: 18px; }.comment-table > div { display: grid; grid-template-columns: 140px 1fr 100px; gap: 16px; padding: 11px 0; border-top: 1px solid #edf0f2; }.comment-table span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }.comment-table time { color: #8b929c; font-size: 12px; }
.article-form label { display: grid; gap: 6px; margin-top: 15px; color: #555d68; font-size: 13px; }.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }fieldset { margin: 15px 0 0; padding: 12px; border: 1px solid #dfe2e7; border-radius: 7px; }legend { color: #555d68; font-size: 13px; }.check-label { display: inline-flex !important; margin: 4px 12px 4px 0 !important; align-items: center; grid-template-columns: auto 1fr; }.check-label input { width: auto; }
.form-actions { display: flex; margin-top: 16px; justify-content: space-between; }.file-button { padding: 10px 14px; color: #555d68; background: #edf0f3; }.file-button input { display: none; }.preview-panel { min-height: 500px; overflow: auto; }.preview-panel :deep(.markdown-content) { font-size: 14px; }
.data-table { margin-top: 16px; }.table-row { display: grid; grid-template-columns: minmax(240px, 1fr) 85px 100px 130px; align-items: center; gap: 14px; padding: 13px 0; border-top: 1px solid #edf0f2; }.table-row > div:first-child { display: grid; }.table-row small { color: #949ba5; }.status { width: fit-content; padding: 3px 8px; border-radius: 99px; font-size: 12px; }.status.published { color: #218358; background: #e7f7ef; }.status.draft { color: #8a6b24; background: #fff5d9; }.row-actions { display: flex; gap: 6px; }.row-actions .danger, .comment-admin footer button { color: #c54b60; }
.taxonomy-panel form { display: grid; grid-template-columns: 1fr auto; gap: 10px; margin-top: 18px; }.taxonomy-items { margin-top: 18px; }.taxonomy-items > div { display: grid; grid-template-columns: 1fr 1fr auto; align-items: center; gap: 10px; padding: 10px 0; border-top: 1px solid #edf0f2; }.taxonomy-items code { color: #9097a1; }.taxonomy-items button { color: #c54b60; background: transparent; }
.comment-admin > article { padding: 16px 0; border-top: 1px solid #edf0f2; }.comment-admin article > div, .comment-admin footer { display: flex; justify-content: space-between; gap: 14px; }.comment-admin time { color: #9299a3; font-size: 12px; }.comment-admin article p { line-height: 1.7; white-space: pre-wrap; }.comment-admin footer { align-items: center; color: #d96578; }
@media (max-width: 980px) { .admin-sidebar { position: static; width: 100%; min-height: auto; }.admin-sidebar nav { display: flex; margin-top: 20px; overflow-x: auto; }.sign-out { margin-top: 16px; }.admin-content { width: 100%; margin-left: 0; padding: 24px 20px 60px; }.stat-grid { grid-template-columns: 1fr 1fr; }.dashboard-grid, .editor-grid { grid-template-columns: 1fr; } }
@media (max-width: 620px) { .stat-grid { grid-template-columns: 1fr; }.admin-topbar { align-items: flex-start; }.form-row { grid-template-columns: 1fr; }.table-row { grid-template-columns: 1fr auto; }.table-row > span:nth-of-type(2) { display: none; }.comment-table > div { grid-template-columns: 1fr; }.bar-column small { display: none; } }
</style>
