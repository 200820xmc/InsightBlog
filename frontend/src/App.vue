<script setup lang="ts">
import { computed } from "vue";
import { useRoute } from "vue-router";

import SiteFooter from "./components/SiteFooter.vue";
import SiteHeader from "./components/SiteHeader.vue";

const route = useRoute();
const isAdminLayout = computed(() => route.meta.layout === "admin");
</script>

<template>
  <div class="app-shell">
    <SiteHeader v-if="!isAdminLayout" />

    <main :class="{ 'main-content': !isAdminLayout, 'admin-main': isAdminLayout }">
      <RouterView />
    </main>

    <SiteFooter v-if="!isAdminLayout" />
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
}

.main-content {
  width: min(
    var(--content-width),
    calc(100% - 40px)
  );
  margin: 0 auto;
  padding: 24px;
  flex: 1;
}

.admin-main {
  width: 100%;
  flex: 1;
}

@media (max-width: 640px) {
  .main-content {
    width: 100%;
    padding: 20px;
  }
}
</style>
