<script setup lang="ts">
import { onBeforeUnmount, onMounted, reactive, ref } from "vue";
import { RouterLink } from "vue-router";

import ArticleCard from "../components/ArticleCard.vue";
import EmptyState from "../components/EmptyState.vue";
import FavouriteUndo from "../components/FavouriteUndo.vue";
import FormField from "../components/FormField.vue";
import LoadingState from "../components/LoadingState.vue";
import { useSubmit } from "../composables/useSubmit";
import { latestBirthDate } from "../dates";
import { useAuthStore } from "../stores/auth";
import { useFavouritesStore } from "../stores/favourites";

const auth = useAuthStore();
const favourites = useFavouritesStore();
const favouritesError = ref("");
const { errors, submitting, run } = useSubmit();
const saved = ref(false);
const maxBirthDate = latestBirthDate();

const form = reactive({
  username: auth.user?.username ?? "",
  email: auth.user?.email ?? "",
  date_of_birth: auth.user?.date_of_birth ?? "",
});

async function save(): Promise<void> {
  saved.value = false;
  saved.value = await run(() => auth.updateProfile({ ...form }));
}

async function loadFavourites(): Promise<void> {
  favouritesError.value = "";
  try {
    await favourites.load();
  } catch {
    favouritesError.value = "We couldn't load your favourites right now.";
  }
}

onMounted(() => {
  favourites.clearUndo();
  void loadFavourites();
});
onBeforeUnmount(() => favourites.clearUndo());
</script>

<template>
  <header class="n37-hero pb-4">
    <h1 id="profile-heading">My Profile</h1>
    <p class="n37-sub">Update your details and manage your saved articles.</p>
  </header>
  <div class="row g-4">
    <section class="col-lg-5" aria-labelledby="details-heading">
      <div class="n37-panel">
        <h2 id="details-heading" class="h4 mb-3">Your Details</h2>
        <div v-if="saved" id="profile-success" class="alert alert-success" role="status">
          Profile Updated.
        </div>
        <div v-if="errors.__all__" id="form-error" class="alert alert-danger" role="alert">
          {{ errors.__all__.join(" ") }}
        </div>
        <form novalidate @submit.prevent="save">
          <FormField
            id="profile-username"
            v-model="form.username"
            label="Username"
            autocomplete="username"
            required
            :errors="errors.username"
          />
          <FormField
            id="profile-email"
            v-model="form.email"
            label="Email"
            type="email"
            autocomplete="email"
            required
            :errors="errors.email"
          />
          <FormField
            id="profile-dob"
            v-model="form.date_of_birth"
            label="Date Of Birth"
            type="date"
            :max="maxBirthDate"
            autocomplete="bday"
            required
            :errors="errors.date_of_birth"
          />
          <button
            id="profile-save"
            type="submit"
            class="btn btn-primary mt-2"
            :disabled="submitting"
          >
            {{ submitting ? "Saving…" : "Save Changes" }}
          </button>
        </form>
      </div>
    </section>
    <section class="col-lg-7" aria-labelledby="favourites-heading">
      <h2 id="favourites-heading" class="h4 mb-3">My Favourites</h2>
      <div
        v-if="favouritesError"
        class="alert alert-danger d-flex align-items-center gap-3"
        role="alert"
      >
        <span>{{ favouritesError }}</span>
        <button class="btn btn-outline-n37" type="button" @click="loadFavourites">
          Try Again
        </button>
      </div>
      <LoadingState v-else-if="!favourites.loaded" label="Loading favourites…" />
      <EmptyState
        v-else-if="favourites.articles.length === 0"
        title="No Favourites Yet"
        message="Tap the heart on any article to save it here."
      >
        <RouterLink class="btn btn-outline-n37" :to="{ name: 'home' }">
          Browse The Latest News
        </RouterLink>
      </EmptyState>
      <template v-else>
        <p id="favourites-count" class="text-body-secondary mb-3" role="status">
          {{ favourites.articles.length }}
          {{ favourites.articles.length === 1 ? "Saved Article" : "Saved Articles" }}
        </p>
        <div id="favourites-list" class="row row-cols-1 row-cols-md-2 g-4">
          <div v-for="(article, index) in favourites.articles" :key="article.id" class="col">
            <ArticleCard :article="article" :index="index" />
          </div>
        </div>
      </template>
    </section>
  </div>
  <FavouriteUndo />
</template>
