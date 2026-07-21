import type {
  Article,
  ArticleListResponse,
  ArticleQueryParams,
} from "../types/article";
import request from "./request";

// 获取文章列表，支持分页、搜索、状态、分类和标签筛选。
export async function getArticles(
  params: ArticleQueryParams = {},
): Promise<ArticleListResponse> {
  const response = await request.get<ArticleListResponse>(
    "/articles",
    { params },
  );

  return response.data;
}

// 使用 Slug 获取公开文章详情。
export async function getArticleBySlug(
  slug: string,
): Promise<Article> {
  const response = await request.get<Article>(
    `/articles/slug/${encodeURIComponent(slug)}`,
  );

  return response.data;
}
