// @vitest-environment jsdom
import { describe, expect, it } from "vitest";

import { renderSafeMarkdown } from "./markdown";

describe("renderSafeMarkdown", () => {
  it("renders common Markdown", () => {
    const html = renderSafeMarkdown("## 标题\n\n- 条目");

    expect(html).toContain("<h2>标题</h2>");
    expect(html).toContain("<li>条目</li>");
  });

  it("removes unsafe scripts and event handlers", () => {
    const html = renderSafeMarkdown(
      '<script>alert("xss")</script><img src="x" onerror="alert(1)">',
    );

    expect(html).not.toContain("<script");
    expect(html).not.toContain("onerror");
  });
});
