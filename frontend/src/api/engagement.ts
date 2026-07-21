import type {
  BlogComment,
  CommentCreate,
  Engagement,
} from "../types/engagement";
import request from "./request";

export async function recordArticleView(articleId: number, visitorId: string): Promise<Engagement> {
  const response = await request.post<Engagement>(`/articles/${articleId}/view`, { visitor_id: visitorId });
  return response.data;
}

export async function setArticleLike(articleId: number, visitorId: string, liked: boolean): Promise<Engagement> {
  const url = `/articles/${articleId}/like`;
  const payload = { visitor_id: visitorId };
  const response = liked
    ? await request.post<Engagement>(url, payload)
    : await request.delete<Engagement>(url, { data: payload });
  return response.data;
}

export async function getComments(articleId: number, visitorId: string): Promise<BlogComment[]> {
  const response = await request.get<BlogComment[]>(`/articles/${articleId}/comments`, {
    params: { visitor_id: visitorId },
  });
  return response.data;
}

export async function createComment(articleId: number, payload: CommentCreate): Promise<BlogComment> {
  const response = await request.post<BlogComment>(`/articles/${articleId}/comments`, payload);
  return response.data;
}

export async function setCommentLike(commentId: number, visitorId: string, liked: boolean): Promise<BlogComment> {
  const url = `/comments/${commentId}/like`;
  const payload = { visitor_id: visitorId };
  const response = liked
    ? await request.post<BlogComment>(url, payload)
    : await request.delete<BlogComment>(url, { data: payload });
  return response.data;
}
