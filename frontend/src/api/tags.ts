import type { Tag } from "../types/tag";
import request from "./request";

// 获取全部文章标签。
export async function getTags(): Promise<Tag[]> {
  const response = await request.get<Tag[]>("/tags");
  return response.data;
}
