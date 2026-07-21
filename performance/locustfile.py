"""InsightBlog 固定负载模型：15 秒预热，随后由运行命令采样 60 秒。"""

import hashlib
import itertools
import logging
import os

import gevent
from locust import HttpUser, between, events, task
from dotenv import load_dotenv

load_dotenv(".env")

WARMUP_SECONDS = int(os.getenv("LOCUST_WARMUP_SECONDS", "15"))
ARTICLE_ID = int(os.getenv("LOCUST_ARTICLE_ID", "304"))
ARTICLE_SLUG = os.getenv(
    "LOCUST_ARTICLE_SLUG",
    "perf-20260721-2340-article-299",
)
_user_sequence = itertools.count(1)
PROFILE = os.getenv("LOCUST_PROFILE", "mixed")


def _reset_stats_after_warmup(environment) -> None:
    if environment.runner is None:
        return

    logging.info("Warm-up complete; resetting Locust statistics")
    environment.stats.reset_all()


@events.test_start.add_listener
def schedule_stats_reset(environment, **_kwargs) -> None:
    """所有轮次在相同预热时间后清零统计。"""

    gevent.spawn_later(
        WARMUP_SECONDS,
        _reset_stats_after_warmup,
        environment,
    )


class BlogReader(HttpUser):
    """60% 列表、25% 详情、10% 搜索、5% 互动写入。"""

    abstract = PROFILE != "mixed"
    wait_time = between(0.1, 0.3)

    def on_start(self) -> None:
        self.user_number = next(_user_sequence)
        self.write_number = 0

    @task(60)
    def article_list(self) -> None:
        self.client.get(
            "/articles?page=1&page_size=5&status=published",
            name="GET /articles [list]",
        )

    @task(25)
    def article_detail(self) -> None:
        self.client.get(
            f"/articles/slug/{ARTICLE_SLUG}",
            name="GET /articles/slug/:slug [detail]",
        )

    @task(10)
    def article_search(self) -> None:
        self.client.get(
            "/articles?page=1&page_size=5&status=published"
            "&keyword=Article%20299",
            name="GET /articles [search]",
        )

    @task(5)
    def interaction_write(self) -> None:
        self.write_number += 1
        seed = f"{self.user_number}:{self.write_number}".encode()
        visitor_id = "c0de" + hashlib.sha256(seed).hexdigest()[4:]
        self.client.post(
            f"/articles/{ARTICLE_ID}/view",
            json={"visitor_id": visitor_id},
            name="POST /articles/:id/view [write]",
        )


class AdminAnalyticsReader(HttpUser):
    """后台统计专用对照组，复用相同用户数、预热和采样时长。"""

    abstract = PROFILE != "admin"
    wait_time = between(0.1, 0.3)

    @task
    def analytics(self) -> None:
        self.client.get(
            "/admin/analytics?days=14",
            headers={"X-Admin-Token": os.environ["ADMIN_TOKEN"]},
            name="GET /admin/analytics",
        )
