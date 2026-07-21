import type { Category } from "./category";

// 归档接口不返回正文，只包含时间线展示所需字段。
export interface ArchiveArticle {
  id: number;
  title: string;
  slug: string;
  published_at: string | null;
  created_at: string;
  category: Category | null;
}
