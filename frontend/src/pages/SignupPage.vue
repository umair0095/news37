<script setup lang="ts">
import { reactive } from "vue";
import { RouterLink, useRouter } from "vue-router";

import FormField from "../components/FormField.vue";
import { useSubmit } from "../composables/useSubmit";
import { latestBirthDate } from "../dates";
import { useAuthStore, type SignupData } from "../stores/auth";

const auth = useAuthStore();
const router = useRouter();
const { errors, submitting, run } = useSubmit();
const maxBirthDate = latestBirthDate();

const form = reactive<SignupData>({
  username: "",
  email: "",
  date_of_birth: "",
  password1: "",
  password2: "",
});

async function submit(): Promise<void> {
  if (await run(() => auth.signup({ ...form }))) {
    await router.push({ name: "home" });
  }
}
</script>

<template>
  <section class="row justify-content-center">
    <div class="col-md-8 col-lg-6">
      <header class="n37-hero text-center pb-4">
        <h1>Create An Account</h1>
        <p class="n37-sub">
          Join News37 to save articles and comment on the stories you read.
        </p>
      </header>
      <div class="n37-panel">
        <div v-if="errors.__all__" id="form-error" class="alert alert-danger" role="alert">
          {{ errors.__all__.join(" ") }}
        </div>
        <form novalidate @submit.prevent="submit">
          <FormField
            id="signup-username"
            v-model="form.username"
            label="Username"
            autocomplete="username"
            required
            :errors="errors.username"
          />
          <FormField
            id="signup-email"
            v-model="form.email"
            label="Email"
            type="email"
            autocomplete="email"
            required
            :errors="errors.email"
          />
          <FormField
            id="signup-dob"
            v-model="form.date_of_birth"
            label="Date Of Birth"
            type="date"
            :max="maxBirthDate"
            autocomplete="bday"
            required
            :errors="errors.date_of_birth"
          />
          <div class="row g-md-3">
            <div class="col-md-6">
              <FormField
                id="signup-password1"
                v-model="form.password1"
                label="Password"
                type="password"
                autocomplete="new-password"
                required
                :errors="errors.password1"
              />
            </div>
            <div class="col-md-6">
              <FormField
                id="signup-password2"
                v-model="form.password2"
                label="Confirm Password"
                type="password"
                autocomplete="new-password"
                required
                :errors="errors.password2"
              />
            </div>
          </div>
          <button
            id="signup-submit"
            type="submit"
            class="btn btn-primary w-100 mt-2"
            :disabled="submitting"
          >
            {{ submitting ? "Creating Account…" : "Sign Up" }}
          </button>
        </form>
      </div>
      <p class="mt-4 text-center">
        Already Have An Account?
        <RouterLink :to="{ name: 'login' }">Log In</RouterLink>
      </p>
    </div>
  </section>
</template>
