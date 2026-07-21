import DOMPurify from "dompurify";
import { marked } from "marked";

// Markdown 转为 HTML 后立即清理，调用方只能得到安全内容。
export function renderSafeMarkdown(content: string): string {
  const rendered = marked.parse(content, {
    async: false,
    breaks: true,
    gfm: true,
  });

  return DOMPurify.sanitize(rendered);
}
