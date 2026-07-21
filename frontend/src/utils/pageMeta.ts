const SITE_NAME = "InsightBlog";
const DEFAULT_DESCRIPTION = "InsightBlog：记录技术实践、学习过程与个人思考。";

function setMetaTag(selector: string, attribute: string, content: string): void {
  let element = document.head.querySelector<HTMLMetaElement>(selector);

  if (!element) {
    element = document.createElement("meta");
    const [name, value] = attribute.split("=");
    if (name && value) {
      element.setAttribute(name, value);
    }
    document.head.appendChild(element);
  }

  element.content = content;
}

// 同时维护普通描述和 Open Graph，供搜索结果及分享卡片读取。
export function updatePageMeta(
  title = SITE_NAME,
  description = DEFAULT_DESCRIPTION,
  type: "website" | "article" = "website",
): void {
  const fullTitle = title === SITE_NAME ? SITE_NAME : `${title} | ${SITE_NAME}`;

  document.title = fullTitle;
  setMetaTag('meta[name="description"]', "name=description", description);
  setMetaTag('meta[property="og:title"]', "property=og:title", fullTitle);
  setMetaTag('meta[property="og:description"]', "property=og:description", description);
  setMetaTag('meta[property="og:type"]', "property=og:type", type);
  setMetaTag('meta[property="og:url"]', "property=og:url", window.location.href);
}
