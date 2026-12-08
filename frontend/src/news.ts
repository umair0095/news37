import { apiFetch } from "./api";

export type Links = Record<string, string | null>;

export interface Category {
    name: string;
    slug: string;
    links?: Links;
}

export interface Article {
    id: number;
    headline: string;
    source: string;
    summary: string;
    url: string;
    image_url: string | null;
    published_at: string;
    category: Category;
    links: Links;
}

export interface ArticlePage {
    results: Article[];
    page: number;
    total_pages: number;
    count: number;
    links: Links;
}

export interface ArticleQuery {
    q?: string;
    category?: string;
    page?: number;
}

export function fetchArticles(query: ArticleQuery): Promise<ArticlePage> {
    const params = new URLSearchParams();
    if (query.q) {
        params.set("q", query.q);
    }
    if (query.category) {
        params.set("category", query.category);
    }
    if (query.page && query.page > 1) {
        params.set("page", String(query.page));
    }
    const search = params.toString();
    return apiFetch<ArticlePage>(`/articles/${search ? `?${search}` : ""}`);
}

export async function fetchArticle(id: number): Promise<Article> {
    const data = await apiFetch<{ article: Article }>(`/articles/${id}/`);
    return data.article;
}
