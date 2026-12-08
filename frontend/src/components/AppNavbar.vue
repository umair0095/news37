<script setup lang="ts">
import { ref, watch } from "vue";
import { RouterLink, useRoute, useRouter } from "vue-router";

import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const route = useRoute();
const router = useRouter();
const menuOpen = ref(false);

watch(
  () => route.fullPath,
  () => {
    menuOpen.value = false;
  },
);

async function logout(): Promise<void> {
  await auth.logout();
  await router.push({ name: "login" });
}
</script>

<template>
  <nav class="navbar navbar-expand-md n37-navbar" aria-label="Main">
    <div class="container-lg">
      <RouterLink class="navbar-brand n37-brand" :to="{ name: 'home' }">
        News37
      </RouterLink>
      <button
        class="navbar-toggler"
        type="button"
        aria-controls="main-nav"
        :aria-expanded="menuOpen"
        :aria-label="menuOpen ? 'Close menu' : 'Open menu'"
        @click="menuOpen = !menuOpen"
      >
        <span class="navbar-toggler-icon"></span>
      </button>
      <div
        id="main-nav"
        class="collapse navbar-collapse"
        :class="{ show: menuOpen }"
      >
        <ul class="navbar-nav n37-nav-centre">
          <li class="nav-item">
            <RouterLink
              class="nav-link n37-nav-link"
              exact-active-class="active"
              :to="{ name: 'home' }"
            >
              Home
            </RouterLink>
          </li>
        </ul>
        <div
          v-if="auth.isLoggedIn"
          class="d-flex align-items-center gap-3 py-2 py-md-0 ms-md-auto"
        >
          <RouterLink
            id="nav-profile"
            class="n37-username"
            :to="{ name: 'profile' }"
          >
            <span class="visually-hidden">My profile: </span>
            {{ auth.user?.username }}
          </RouterLink>
          <button
            id="nav-logout"
            type="button"
            class="btn btn-outline-n37"
            @click="logout"
          >
            Log Out
          </button>
        </div>
        <div v-else class="d-flex gap-2 py-2 py-md-0 ms-md-auto">
          <RouterLink
            id="nav-login"
            class="btn btn-outline-n37"
            :to="{ name: 'login' }"
          >
            Log In
          </RouterLink>
          <RouterLink
            id="nav-signup"
            class="btn btn-primary"
            :to="{ name: 'signup' }"
          >
            Sign Up
          </RouterLink>
        </div>
      </div>
    </div>
  </nav>
</template>