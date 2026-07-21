<script setup lang="ts">
import SiteFooter from "./components/SiteFooter.vue";
import SiteHeader from "./components/SiteHeader.vue";
</script>

<template>
  <div class="app-shell">
    <SiteHeader />

    <main class="main-content">
      <RouterView />
    </main>

    <SiteFooter />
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

@media (max-width: 640px) {
  .main-content {
    width: 100%;
    padding: 20px;
  }
}
</style>
