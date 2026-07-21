import type { ArchiveArticle } from "../types/archive";
import request from "./request";

// 获取全部已发布文章的轻量归档列表。
export async function getArchiveArticles(): Promise<ArchiveArticle[]> {
  const response = await request.get<ArchiveArticle[]>("/archive");
  return response.data;
}

// 随机获取一篇已发布文章。
export async function getRandomArticle(): Promise<ArchiveArticle> {
  const response = await request.get<ArchiveArticle>("/random-article");
  return response.data;
}
