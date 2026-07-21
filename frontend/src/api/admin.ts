import type { AdminAnalytics } from "../types/admin";
import type {
  Article,
  ArticleListResponse,
  ArticleMutation,
} from "../types/article";
import type { Category } from "../types/category";
import type { BlogComment } from "../types/engagement";
import type { Tag } from "../types/tag";
import request from "./request";

function adminHeaders(token: string): Record<string, string> {
  return { "X-Admin-Token": token };
}

export async function getAdminAnalytics(token: string): Promise<AdminAnalytics> {
  const response = await request.get<AdminAnalytics>("/admin/analytics", {
    headers: adminHeaders(token),
  });
  return response.data;
}

export async function getAdminArticles(token: string): Promise<Article[]> {
  const [published, drafts] = await Promise.all([
    request.get<ArticleListResponse>("/articles", {
      params: { page: 1, page_size: 100, status: "published" },
    }),
    request.get<ArticleListResponse>("/articles", {
      params: { page: 1, page_size: 100, status: "draft" },
      headers: adminHeaders(token),
    }),
  ]);
  return [...published.data.items, ...drafts.data.items]
    .sort((left, right) => right.id - left.id);
}

export async function saveAdminArticle(
  token: string,
  payload: ArticleMutation,
  articleId?: number,
): Promise<Article> {
  const response = articleId
    ? await request.put<Article>(`/articles/${articleId}`, payload, { headers: adminHeaders(token) })
    : await request.post<Article>("/articles", payload, { headers: adminHeaders(token) });
  return response.data;
}

export async function deleteAdminArticle(token: string, articleId: number): Promise<void> {
  await request.delete(`/articles/${articleId}`, { headers: adminHeaders(token) });
}

export async function createAdminCategory(token: string, name: string): Promise<Category> {
  const response = await request.post<Category>("/categories", { name }, { headers: adminHeaders(token) });
  return response.data;
}

export async function deleteAdminCategory(token: string, categoryId: number): Promise<void> {
  await request.delete(`/categories/${categoryId}`, { headers: adminHeaders(token) });
}

export async function createAdminTag(token: string, name: string): Promise<Tag> {
  const response = await request.post<Tag>("/tags", { name }, { headers: adminHeaders(token) });
  return response.data;
}

export async function deleteAdminTag(token: string, tagId: number): Promise<void> {
  await request.delete(`/tags/${tagId}`, { headers: adminHeaders(token) });
}

export async function getAdminComments(token: string): Promise<BlogComment[]> {
  const response = await request.get<BlogComment[]>("/admin/comments", {
    headers: adminHeaders(token),
  });
  return response.data;
}

export async function deleteAdminComment(token: string, commentId: number): Promise<void> {
  await request.delete(`/admin/comments/${commentId}`, { headers: adminHeaders(token) });
}
