from django.urls import path

from . import views

app_name = 'blog'
post = 'posts/<int:post_id>/'
urlpatterns = [
    path('', views.index, name='index'),
    path('category/<slug:category_slug>/', views.category_posts,
         name='category_posts'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('posts/create/', views.write_post, name='create_post'),
    path(post, views.post_detail, name='post_detail'),
    path(post + 'edit/', views.write_post, name='edit_post'),
    path(post + 'delete/', views.write_post, {'delete': True},
         name='delete_post'),
    path(post + 'comment/', views.comment, name='add_comment'),
    path(post + 'edit_comment/<int:comment_id>/', views.comment,
         name='edit_comment'),
    path(post + 'delete_comment/<int:comment_id>/', views.comment,
         {'delete': True}, name='delete_comment'),
]
