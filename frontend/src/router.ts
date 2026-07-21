import {
  createRouter,
  createWebHistory,
  type RouteRecordRaw,
} from "vue-router";

// 页面按功能拆分并使用懒加载，避免首页一次加载全部代码。
const routes: RouteRecordRaw[] = [
  {
    path: "/",
    name: "home",
    component: () => import("./views/HomeView.vue"),
  },
  {
    path: "/articles/:slug",
    name: "article-detail",
    component: () => import("./views/ArticleDetailView.vue"),
    // 将路由 slug 作为普通组件属性，降低页面与路由实例的耦合。
    props: true,
  },
  {
    path: "/search",
    name: "search",
    component: () => import("./views/SearchView.vue"),
  },
  {
    path: "/archives",
    name: "archives",
    component: () => import("./views/SectionPlaceholderView.vue"),
    props: {
      title: "文章归档",
      description: "后续将在这里按年份和月份整理已发布文章。",
    },
  },
  {
    path: "/categories",
    name: "categories",
    component: () => import("./views/TaxonomyView.vue"),
    props: { kind: "category" },
  },
  {
    path: "/tags",
    name: "tags",
    component: () => import("./views/TaxonomyView.vue"),
    props: { kind: "tag" },
  },
  {
    path: "/about",
    name: "about",
    component: () => import("./views/SectionPlaceholderView.vue"),
    props: {
      title: "关于我",
      description: "这里将介绍博主、博客定位和使用的技术栈。",
    },
  },
  {
    path: "/:pathMatch(.*)*",
    name: "not-found",
    component: () => import("./views/NotFoundView.vue"),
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

export default router;
