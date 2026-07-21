// @vitest-environment jsdom
import { beforeEach, describe, expect, it } from "vitest";

import { updatePageMeta } from "./pageMeta";

describe("updatePageMeta", () => {
  beforeEach(() => {
    document.head.innerHTML = "";
  });

  it("updates title, description and Open Graph metadata", () => {
    updatePageMeta("测试文章", "测试描述", "article");

    expect(document.title).toBe("测试文章 | InsightBlog");
    expect(document.querySelector('meta[name="description"]')?.getAttribute("content"))
      .toBe("测试描述");
    expect(document.querySelector('meta[property="og:type"]')?.getAttribute("content"))
      .toBe("article");
  });
});
