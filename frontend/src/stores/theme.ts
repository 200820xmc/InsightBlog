import { defineStore } from "pinia";
import { ref } from "vue";

// 当前博客只支持亮色和暗色两种主题。
export type ThemeMode = "light" | "dark";

const STORAGE_KEY = "insight-blog-theme";

export const useThemeStore = defineStore(
  "theme",
  () => {
    // 默认使用参考博客的深色风格。
    const mode = ref<ThemeMode>("dark");

    /**
     * 把主题状态同步到 HTML 根元素。
     * CSS 会根据 data-theme 切换颜色变量。
     */
    function applyTheme(): void {
      document.documentElement.dataset.theme = mode.value;
      document.documentElement.style.colorScheme = mode.value;
    }

    /**
     * 应用启动时读取用户之前保存的主题。
     * 如果没有保存记录，则继续使用深色主题。
     */
    function initializeTheme(): void {
      const savedTheme = localStorage.getItem(STORAGE_KEY);

      if (savedTheme === "light" || savedTheme === "dark") {
        mode.value = savedTheme;
      }

      applyTheme();
    }

    /**
     * 切换主题并保存选择。
     */
    function toggleTheme(): void {
      mode.value = mode.value === "dark"
        ? "light"
        : "dark";

      localStorage.setItem(
        STORAGE_KEY,
        mode.value,
      );

      applyTheme();
    }

    return {
      mode,
      initializeTheme,
      toggleTheme,
    };
  },
);