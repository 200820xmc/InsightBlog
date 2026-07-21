import {
  createRouter,
  createWebHistory,
  type RouteRecordRaw,
} from "vue-router";

import { updatePageMeta } from "./utils/pageMeta";

// 页面按功能拆分并使用懒加载，避免首页一次加载全部代码。
const routes: RouteRecordRaw[] = [
  {
    path: "/",
    name: "home",
    component: () => import("./views/HomeView.vue"),
    meta: {
      title: "InsightBlog",
      description: "记录技术实践、学习过程与个人思考。",
    },
  },
  {
    path: "/articles/:slug",
    name: "article-detail",
    component: () => import("./views/ArticleDetailView.vue"),
    // 将路由 slug 作为普通组件属性，降低页面与路由实例的耦合。
    props: true,
    meta: {
      title: "文章详情",
      description: "阅读 InsightBlog 的技术实践与学习记录。",
    },
  },
  {
    path: "/search",
    name: "search",
    component: () => import("./views/SearchView.vue"),
    meta: { title: "搜索文章", description: "搜索 InsightBlog 已发布的文章。" },
  },
  {
    path: "/archives",
    name: "archives",
    component: () => import("./views/ArchiveView.vue"),
    meta: { title: "文章归档", description: "按时间浏览 InsightBlog 的全部文章。" },
  },
  {
    path: "/categories",
    name: "categories",
    component: () => import("./views/TaxonomyView.vue"),
    props: { kind: "category" },
    meta: { title: "文章分类", description: "按分类浏览 InsightBlog 的文章。" },
  },
  {
    path: "/tags",
    name: "tags",
    component: () => import("./views/TaxonomyView.vue"),
    props: { kind: "tag" },
    meta: { title: "文章标签", description: "按标签浏览 InsightBlog 的文章。" },
  },
  {
    path: "/about",
    name: "about",
    component: () => import("./views/AboutView.vue"),
    meta: { title: "关于", description: "了解 Ming 与 InsightBlog。" },
  },
  {
    path: "/admin",
    name: "admin",
    component: () => import("./views/AdminView.vue"),
    meta: {
      title: "管理控制台",
      description: "InsightBlog 单作者管理控制台。",
      layout: "admin",
    },
  },
  {
    path: "/:pathMatch(.*)*",
    name: "not-found",
    component: () => import("./views/NotFoundView.vue"),
    meta: { title: "页面不存在", description: "访问的页面不存在。" },
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,

  // 每次进入新页面时回到页面顶部。
  scrollBehavior() {
    return {
      top: 0,
      behavior: "smooth",
    };
  },
});

router.afterEach((to) => {
  updatePageMeta(
    typeof to.meta.title === "string" ? to.meta.title : "InsightBlog",
    typeof to.meta.description === "string" ? to.meta.description : undefined,
  );
});

export default router;
