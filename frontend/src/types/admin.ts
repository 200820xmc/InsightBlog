import type { BlogComment } from "./engagement";

export interface AnalyticsSummary {
  total_views: number;
  today_views: number;
  unique_visitors: number;
  total_likes: number;
  total_comments: number;
}

export interface TrafficPoint {
  date: string;
  views: number;
  visitors: number;
}

export interface PopularArticle {
  id: number;
  title: string;
  slug: string;
  views: number;
  likes: number;
  comments: number;
}

export interface AdminAnalytics {
  summary: AnalyticsSummary;
  trend: TrafficPoint[];
  popular_articles: PopularArticle[];
  recent_comments: BlogComment[];
}
