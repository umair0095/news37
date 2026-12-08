import { apiFetch } from "./api";
import type { Links } from "./news";

export const COMMENT_MAX_LENGTH = 1000;

export interface CommentAuthor {
    id: number;
    username: string;
}

export interface ArticleComment {
    id: number;
    parent_id: number | null;
    body: string;
    author: CommentAuthor | null;
    created_at: string;
    is_deleted: boolean;
    links: Links;
    replies?: ArticleComment[];
}

export interface CommentThreads {
    comments: ArticleComment[];
    count: number;
    links: Links;
}

export function fetchComments(articleId: number): Promise<CommentThreads> {
    return apiFetch<CommentThreads>(`/articles/${articleId}/comments/`);
}

export async function postComment(
    articleId: number,
    body: string,
    parentId: number | null = null,
): Promise<ArticleComment> {
    const data = await apiFetch<{ comment: ArticleComment }>(
        `/articles/${articleId}/comments/`,
        "POST",
        { body, parent_id: parentId },
    );
    return data.comment;
}

export async function deleteComment(id: number): Promise<void> {
    await apiFetch(`/comments/${id}/`, "DELETE");
}
