import {
  createRouter,
  createWebHistory,
  type RouteRecordRaw,
} from "vue-router";

// 当前阶段只配置首页和 404 页面。
// 文章、归档、分类等路由将在对应功能阶段加入。
const routes: RouteRecordRaw[] = [
  {
    path: "/",
    name: "home",
    component: () => import("./views/HomeView.vue"),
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
    component: () => import("./views/SectionPlaceholderView.vue"),
    props: {
      title: "文章分类",
      description: "后续将在这里展示全部分类和对应文章。",
    },
  },
  {
    path: "/tags",
    name: "tags",
    component: () => import("./views/SectionPlaceholderView.vue"),
    props: {
      title: "文章标签",
      description: "后续将在这里展示标签及其关联文章。",
    },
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
