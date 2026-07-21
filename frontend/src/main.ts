import { createApp } from "vue";
import { createPinia } from "pinia";

import App from "./App.vue";
import router from "./router";
import { useThemeStore } from "./stores/theme";

import "@fontsource/lxgw-wenkai/500.css";

import "./assets/styles/variables.css";
import "./assets/styles/base.css";

const app = createApp(App);
const pinia = createPinia();

app.use(pinia);

const themeStore = useThemeStore(pinia);
themeStore.initializeTheme();

app.use(router);
app.mount("#app");
