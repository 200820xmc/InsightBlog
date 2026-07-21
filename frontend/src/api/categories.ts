import type { Category } from "../types/category";
import request from "./request";

// 获取全部文章分类。
export async function getCategories(): Promise<Category[]> {
  const response = await request.get<Category[]>("/categories");
  return response.data;
}
