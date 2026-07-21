const VISITOR_SEED_KEY = "insightblog_visitor_seed";

function getLocalSeed(): string {
  const existing = localStorage.getItem(VISITOR_SEED_KEY);
  if (existing) {
    return existing;
  }

  const seed = crypto.randomUUID?.() ?? `${Date.now()}-${Math.random()}`;
  localStorage.setItem(VISITOR_SEED_KEY, seed);
  return seed;
}

function fallbackHash(value: string): string {
  let hash = 2166136261;
  for (let index = 0; index < value.length; index += 1) {
    hash ^= value.charCodeAt(index);
    hash = Math.imul(hash, 16777619);
  }
  return Math.abs(hash).toString(16).padStart(8, "0").repeat(8).slice(0, 64);
}

/**
 * 只在浏览器本地组合低敏感特征和随机种子，服务端仅收到 SHA-256 哈希。
 * 清除站点数据后会生成新的匿名身份。
 */
export async function getVisitorId(): Promise<string> {
  const fingerprint = [
    navigator.userAgent,
    navigator.language,
    navigator.platform,
    navigator.hardwareConcurrency,
    `${screen.width}x${screen.height}`,
    Intl.DateTimeFormat().resolvedOptions().timeZone,
    getLocalSeed(),
  ].join("|");

  if (!crypto.subtle) {
    return fallbackHash(fingerprint);
  }

  const bytes = new TextEncoder().encode(fingerprint);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest))
    .map((byte) => byte.toString(16).padStart(2, "0"))
    .join("");
}
