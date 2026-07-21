import type { Category } from "./category";
import type { Tag } from "./tag";

// 后端当前支持草稿和已发布两种文章状态。
export type ArticleStatus = "draft" | "published";

// 与 FastAPI 的 ArticleResponse 保持一致。
export interface Article {
  id: number;
  title: string;
  slug: string;
  content: string;
  status: ArticleStatus;
  category: Category | null;
  tags: Tag[];
  published_at: string | null;
  created_at: string;
  updated_at: string;
}

// 与分页接口 ArticleListResponse 保持一致。
export interface ArticleListResponse {
  items: Article[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

// GET /articles 支持的公开查询参数。
export interface ArticleQueryParams {
  page?: number;
  page_size?: number;
  keyword?: string;
  status?: ArticleStatus;
  category_id?: number;
  tag_id?: number;
}

// 文章详情页底部的相邻文章导航。
export interface ArticleNavigation {
  previous: Article | null;
  next: Article | null;
}

// Markdown 正文生成的目录条目。
export interface ArticleHeading {
  id: string;
  text: string;
  level: 2 | 3;
}

export interface ArticleMutation {
  title: string;
  content: string;
  status: ArticleStatus;
  slug?: string;
  category_id: number | null;
  tag_ids: number[];
}
