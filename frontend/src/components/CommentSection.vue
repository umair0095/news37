<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";

import { fetchComments, postComment, type CommentThreads } from "../comments";
import { useAuthStore } from "../stores/auth";
import CommentForm from "./CommentForm.vue";
import CommentItem from "./CommentItem.vue";
import LoadingState from "./LoadingState.vue";

const props = defineProps<{ articleId: number }>();

const auth = useAuthStore();
const route = useRoute();
const threads = ref<CommentThreads | null>(null);
const error = ref("");

const countLabel = computed(() => {
  const count = threads.value?.count ?? 0;
  return `${count} ${count === 1 ? "comment" : "comments"}`;
});

async function load(): Promise<void> {
  error.value = "";
  try {
    threads.value = await fetchComments(props.articleId);
  } catch {
    error.value = "We couldn't load the comments right now.";
  }
}

async function sendComment(body: string): Promise<void> {
  await postComment(props.articleId, body);
  await load();
}

watch(() => props.articleId, load, { immediate: true });
</script>

<template>
  <section id="comments" class="n37-comments" aria-labelledby="comments-heading">
    <h2 id="comments-heading" class="h3 mb-1">Comments</h2>
    <p id="comments-count" class="text-body-secondary mb-4" role="status">
      {{ threads ? countLabel : "" }}
    </p>

    <div v-if="auth.isLoggedIn" class="n37-panel mb-4">
      <CommentForm
        id-prefix="comment"
        label="Add a comment"
        submit-label="Post comment"
        :send="sendComment"
      />
    </div>
    <p v-else class="n37-panel mb-4">
      <RouterLink id="comments-login" :to="{ name: 'login', query: { redirect: route.fullPath } }">
        Log in</RouterLink
      >
      to join the conversation.
    </p>

    <div v-if="error" class="alert alert-danger d-flex align-items-center gap-3" role="alert">
      <span>{{ error }}</span>
      <button class="btn btn-outline-n37" type="button" @click="load">Try again</button>
    </div>
    <LoadingState v-else-if="!threads" label="Loading comments…" />
    <p v-else-if="threads.comments.length === 0" id="comments-empty" class="text-body-secondary">
      No comments yet. Be the first to share your thoughts.
    </p>
    <ul v-else id="comment-list" class="list-unstyled d-grid gap-3 mb-0">
      <li v-for="comment in threads.comments" :key="comment.id">
        <CommentItem :comment="comment" :article-id="articleId" @changed="load" />
      </li>
    </ul>
  </section>
</template>
