import type { HealthResponse } from "../types/api";
import request from "./request";

// 检查 FastAPI 服务是否可用。
export async function getHealth(): Promise<HealthResponse> {
  const response = await request.get<HealthResponse>("/health");
  return response.data;
}
