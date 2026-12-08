<script setup lang="ts">
import { computed, nextTick, ref } from "vue";

import { deleteComment, postComment, type ArticleComment } from "../comments";
import { formatDateTime } from "../dates";
import { useAuthStore } from "../stores/auth";
import CommentForm from "./CommentForm.vue";

const props = defineProps<{
  comment: ArticleComment;
  articleId: number;
}>();

const emit = defineEmits<{ changed: [] }>();

const auth = useAuthStore();
const replying = ref(false);
const confirming = ref(false);
const deleting = ref(false);
const deleteError = ref("");
const replyButton = ref<HTMLButtonElement | null>(null);

const threadId = computed(() => props.comment.parent_id ?? props.comment.id);
const isOwn = computed(
  () => !props.comment.is_deleted && auth.user !== null && props.comment.author?.id === auth.user.id,
);
const canReply = computed(() => auth.isLoggedIn && !props.comment.is_deleted);

async function sendReply(body: string): Promise<void> {
  await postComment(props.articleId, body, threadId.value);
  replying.value = false;
  emit("changed");
}

async function closeReply(): Promise<void> {
  replying.value = false;
  await nextTick();
  replyButton.value?.focus();
}

async function remove(): Promise<void> {
  deleting.value = true;
  deleteError.value = "";
  try {
    await deleteComment(props.comment.id);
    emit("changed");
  } catch {
    deleteError.value = "We couldn't delete this comment. Please try again.";
  } finally {
    deleting.value = false;
    confirming.value = false;
  }
}
</script>

<template>
  <article
    :id="`comment-${comment.id}`"
    class="n37-comment"
    :class="{ 'n37-comment--deleted': comment.is_deleted }"
    :aria-label="comment.author ? `Comment by ${comment.author.username}` : 'Deleted comment'"
  >
    <header class="n37-comment-meta">
      <span class="n37-comment-author">{{ comment.author?.username ?? "Deleted" }}</span>
      <span aria-hidden="true">·</span>
      <time :datetime="comment.created_at">{{ formatDateTime(comment.created_at) }}</time>
    </header>
    <p v-if="comment.is_deleted" class="n37-comment-body fst-italic">
      This comment was deleted.
    </p>
    <p v-else class="n37-comment-body">{{ comment.body }}</p>

    <div v-if="(canReply || isOwn) && !confirming" class="n37-comment-actions">
      <button
        v-if="canReply && !replying"
        :id="`reply-button-${comment.id}`"
        ref="replyButton"
        type="button"
        class="n37-link-btn"
        @click="replying = true"
      >
        Reply<span class="visually-hidden"> to {{ comment.author?.username }}</span>
      </button>
      <button
        v-if="isOwn"
        :id="`delete-button-${comment.id}`"
        type="button"
        class="n37-link-btn n37-link-btn--danger"
        @click="confirming = true"
      >
        Delete<span class="visually-hidden"> your comment</span>
      </button>
    </div>
    <div v-if="confirming" class="n37-comment-confirm" role="group" aria-label="Confirm delete">
      <span>Delete this comment?</span>
      <button
        :id="`confirm-delete-${comment.id}`"
        type="button"
        class="btn btn-sm btn-danger"
        :disabled="deleting"
        @click="remove"
      >
        {{ deleting ? "Deleting…" : "Yes, delete" }}
      </button>
      <button
        :id="`cancel-delete-${comment.id}`"
        type="button"
        class="btn btn-sm btn-outline-n37"
        @click="confirming = false"
      >
        Cancel
      </button>
    </div>
    <p v-if="deleteError" class="text-danger small mt-2 mb-0" role="alert">{{ deleteError }}</p>

    <CommentForm
      v-if="replying"
      class="mt-3"
      :id-prefix="`reply-${comment.id}`"
      :label="`Reply to ${comment.author?.username}`"
      submit-label="Post reply"
      :send="sendReply"
      autofocus
      cancellable
      @cancel="closeReply"
    />

    <ul v-if="comment.replies?.length" class="n37-replies list-unstyled" :aria-label="`Replies (${comment.replies.length})`">
      <li v-for="reply in comment.replies" :key="reply.id">
        <CommentItem :comment="reply" :article-id="articleId" @changed="emit('changed')" />
      </li>
    </ul>
  </article>
</template>
