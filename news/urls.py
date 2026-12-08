from django.urls import path

from . import views

app_name = "news"

urlpatterns = [
    path("articles/", views.article_list, name="article-list"),
    path("articles/<int:pk>/", views.article_detail, name="article-detail"),
    path("articles/<int:pk>/comments/", views.comment_list, name="comment-list"),
    path("comments/<int:pk>/", views.comment_detail, name="comment-detail"),
    path("categories/", views.category_list, name="category-list"),
    path("favourites/", views.favourite_list, name="favourite-list"),
    path("favourites/<int:pk>/", views.favourite_detail, name="favourite-detail"),
]
