<script setup lang="ts">
import { ref, watch } from "vue";

import {
  createComment,
  getComments,
  recordArticleView,
  setArticleLike,
  setCommentLike,
} from "../api/engagement";
import type { BlogComment, Engagement } from "../types/engagement";
import { getVisitorId } from "../utils/visitor";

const props = defineProps<{
  articleId: number;
}>();

const visitorId = ref("");
const engagement = ref<Engagement>({ view_count: 0, like_count: 0, comment_count: 0, liked: false });
const comments = ref<BlogComment[]>([]);
const commentContent = ref("");
const loading = ref(false);
const submitting = ref(false);
const message = ref("");

async function loadInteraction(articleId: number): Promise<void> {
  loading.value = true;
  message.value = "";

  try {
    visitorId.value ||= await getVisitorId();
    const [stats, commentList] = await Promise.all([
      recordArticleView(articleId, visitorId.value),
      getComments(articleId, visitorId.value),
    ]);
    engagement.value = stats;
    comments.value = commentList;
  } catch {
    message.value = "互动数据暂时无法加载。";
  } finally {
    loading.value = false;
  }
}

async function toggleArticleLike(): Promise<void> {
  if (!visitorId.value || loading.value) return;
  try {
    engagement.value = await setArticleLike(
      props.articleId,
      visitorId.value,
      !engagement.value.liked,
    );
  } catch {
    message.value = "点赞失败，请稍后重试。";
  }
}

async function submitComment(): Promise<void> {
  const content = commentContent.value.trim();
  if (!content || !visitorId.value || submitting.value) return;

  submitting.value = true;
  message.value = "";
  try {
    const comment = await createComment(props.articleId, {
      visitor_id: visitorId.value,
      content,
    });
    comments.value.unshift(comment);
    engagement.value.comment_count += 1;
    commentContent.value = "";
    message.value = `评论成功，你的访客名称是“${comment.visitor_name}”。`;
  } catch {
    message.value = "评论提交失败，请稍后重试。";
  } finally {
    submitting.value = false;
  }
}

async function toggleCommentLike(comment: BlogComment): Promise<void> {
  if (!visitorId.value) return;
  try {
    const updated = await setCommentLike(comment.id, visitorId.value, !comment.liked);
    const index = comments.value.findIndex((item) => item.id === updated.id);
    if (index >= 0) comments.value[index] = updated;
  } catch {
    message.value = "评论点赞失败，请稍后重试。";
  }
}

watch(
  () => props.articleId,
  (articleId) => void loadInteraction(articleId),
  { immediate: true },
);
</script>

<template>
  <section class="interaction" aria-label="文章互动">
    <div class="interaction-summary">
      <span>◉ {{ engagement.view_count }} 次阅读</span>
      <button
        type="button"
        :class="{ liked: engagement.liked }"
        :aria-pressed="engagement.liked"
        @click="toggleArticleLike"
      >
        ♥ {{ engagement.like_count }} 点赞
      </button>
      <span>💬 {{ engagement.comment_count }} 评论</span>
    </div>

    <div class="comment-editor">
      <h2>发表评论</h2>
      <p>访客名称会由当前浏览器的匿名指纹自动生成，不需要注册。</p>
      <textarea
        v-model="commentContent"
        maxlength="1000"
        rows="4"
        placeholder="写下你的想法……"
      ></textarea>
      <div class="editor-footer">
        <span>{{ commentContent.length }} / 1000</span>
        <button type="button" :disabled="submitting || !commentContent.trim()" @click="submitComment">
          {{ submitting ? "提交中…" : "发表评论" }}
        </button>
      </div>
      <p v-if="message" class="message" aria-live="polite">{{ message }}</p>
    </div>

    <div class="comment-list">
      <h2>全部评论</h2>
      <p v-if="loading" class="empty">正在加载评论…</p>
      <p v-else-if="comments.length === 0" class="empty">还没有评论，欢迎留下第一条。</p>
      <article v-for="comment in comments" v-else :key="comment.id" class="comment">
        <header>
          <strong>{{ comment.visitor_name }}</strong>
          <time :datetime="comment.created_at">
            {{ new Date(comment.created_at).toLocaleString("zh-CN") }}
          </time>
        </header>
        <p>{{ comment.content }}</p>
        <button
          type="button"
          :class="{ liked: comment.liked }"
          :aria-pressed="comment.liked"
          @click="toggleCommentLike(comment)"
        >
          ♥ {{ comment.like_count }}
        </button>
      </article>
    </div>
  </section>
</template>

<style scoped>
.interaction {
  margin-top: 54px;
  padding-top: 30px;
  border-top: 1px solid var(--color-border);
}

.interaction-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 20px;
  color: var(--color-text-secondary);
  font-size: 14px;
}

button {
  color: inherit;
  background: transparent;
  cursor: pointer;
}

.interaction-summary button,
.comment > button {
  padding: 0;
}

button.liked {
  color: var(--color-accent);
}

.comment-editor,
.comment-list {
  margin-top: 38px;
}

h2 {
  margin: 0;
  color: var(--color-heading);
  font-size: 22px;
}

.comment-editor > p,
.empty {
  margin: 8px 0 16px;
  color: var(--color-text-secondary);
  font-size: 14px;
}

textarea {
  width: 100%;
  padding: 14px;
  resize: vertical;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  outline: none;
  color: var(--color-text);
  background: var(--color-surface);
}

textarea:focus {
  border-color: var(--color-accent);
}

.editor-footer {
  display: flex;
  margin-top: 10px;
  align-items: center;
  justify-content: space-between;
  color: var(--color-text-secondary);
  font-size: 13px;
}

.editor-footer button {
  padding: 9px 16px;
  border-radius: var(--radius-small);
  color: var(--color-background);
  background: var(--color-accent);
  font-weight: 700;
}

.editor-footer button:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.message {
  color: var(--color-accent) !important;
}

.comment {
  margin-top: 16px;
  padding: 18px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-small);
  background: var(--color-surface);
}

.comment header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.comment strong {
  color: var(--color-heading);
}

.comment time {
  color: var(--color-text-secondary);
  font-size: 12px;
}

.comment p {
  margin: 12px 0;
  white-space: pre-wrap;
  line-height: 1.7;
}
</style>
