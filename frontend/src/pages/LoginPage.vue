<script setup lang="ts">
import { ref } from "vue";
import { RouterLink, useRoute, useRouter } from "vue-router";

import FormField from "../components/FormField.vue";
import { useSubmit } from "../composables/useSubmit";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const route = useRoute();
const router = useRouter();
const { errors, submitting, run } = useSubmit();

const username = ref("");
const password = ref("");

function safeRedirect(): string {
  const redirect = route.query.redirect;
  return typeof redirect === "string" &&
    redirect.startsWith("/") &&
    !redirect.startsWith("//")
    ? redirect
    : "/";
}

async function submit(): Promise<void> {
  if (await run(() => auth.login(username.value, password.value))) {
    await router.push(safeRedirect());
  }
}
</script>

<template>
  <section class="row justify-content-center">
    <div class="col-md-8 col-lg-5">
      <header class="n37-hero text-center pb-4">
        <h1>Log In</h1>
        <p class="n37-sub">
          Save your favourite stories and join the conversation.
        </p>
      </header>
      <div class="n37-panel">
        <div v-if="errors.__all__" id="form-error" class="alert alert-danger" role="alert">
          {{ errors.__all__.join(" ") }}
        </div>
        <form novalidate @submit.prevent="submit">
          <FormField
            id="login-username"
            v-model="username"
            label="Username"
            autocomplete="username"
            required
            :errors="errors.username"
          />
          <FormField
            id="login-password"
            v-model="password"
            label="Password"
            type="password"
            autocomplete="current-password"
            required
            :errors="errors.password"
          />
          <button
            id="login-submit"
            type="submit"
            class="btn btn-primary w-100 mt-2"
            :disabled="submitting"
          >
            {{ submitting ? "Logging In…" : "Log In" }}
          </button>
        </form>
      </div>
      <p class="mt-4 text-center">
        No Account? <RouterLink :to="{ name: 'signup' }">Sign Up</RouterLink>
      </p>
    </div>
  </section>
</template>
