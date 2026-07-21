export interface Engagement {
  view_count: number;
  like_count: number;
  comment_count: number;
  liked: boolean;
}

export interface BlogComment {
  id: number;
  article_id: number;
  visitor_name: string;
  content: string;
  created_at: string;
  like_count: number;
  liked: boolean;
}

export interface CommentCreate {
  visitor_id: string;
  content: string;
}
