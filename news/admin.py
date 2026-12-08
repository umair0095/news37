from django.contrib import admin

from .models import Article, Category, Comment, Favourite


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "position")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("headline", "source", "category", "published_at")
    list_filter = ("category", "source")
    search_fields = ("headline", "summary")
    date_hierarchy = "published_at"


@admin.register(Favourite)
class FavouriteAdmin(admin.ModelAdmin):
    list_display = ("user", "article", "created_at")
    list_select_related = ("user", "article")
    search_fields = ("user__username", "article__headline")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author", "article", "parent", "is_deleted", "created_at")
    list_filter = ("is_deleted",)
    list_select_related = ("author", "article", "parent")
    search_fields = ("body", "author__username", "article__headline")
