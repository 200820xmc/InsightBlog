import axios from "axios";

// 优先读取环境变量，同时提供本地开发的安全默认值。
export const apiBaseUrl = (
  import.meta.env.VITE_API_BASE_URL
  ?? "http://127.0.0.1:8000"
).replace(/\/+$/, "");

const request = axios.create({
  baseURL: apiBaseUrl,
  timeout: 10_000,
  headers: {
    Accept: "application/json",
  },
});

export default request;
