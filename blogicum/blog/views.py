from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post, User

PAGE_SIZE = 10


def listing(request, template, posts, **context):
    posts = posts.select_related('author', 'category', 'location').annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date', '-pk')
    context['page_obj'] = Paginator(posts, PAGE_SIZE).get_page(
        request.GET.get('page')
    )
    return render(request, f'blog/{template}.html', context)


def index(request):
    return listing(request, 'index', Post.objects.published())


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    return listing(request, 'category', category.posts.published(),
                   category=category)


def profile(request, username):
    user = get_object_or_404(User, username=username)
    posts = user.posts.all()
    if user != request.user:
        posts = posts.published()
    return listing(request, 'profile', posts, profile=user)


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if form.is_valid():
        return redirect('blog:profile', form.save().username)
    return render(request, 'blog/user.html', {'form': form})


def visible_post(request, post_id):
    return get_object_or_404(
        Post,
        Q(author_id=request.user.pk) | Q(pk__in=Post.objects.published()),
        pk=post_id
    )


def post_detail(request, post_id):
    post = visible_post(request, post_id)
    return render(request, 'blog/detail.html', {
        'post': post, 'form': CommentForm(),
        'comments': post.comments.select_related('author'),
    })


@login_required
def write_post(request, post_id=None, delete=False):
    post = get_object_or_404(Post, pk=post_id) if post_id else None
    if post and post.author != request.user:
        return redirect('blog:post_detail', post_id)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if delete and request.method == 'POST':
        post.delete()
        return redirect('blog:profile', request.user.username)
    if form.is_valid():
        form.instance.author = request.user
        form.save()
        if post:
            return redirect('blog:post_detail', post_id)
        return redirect('blog:profile', request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def comment(request, post_id, comment_id=None, delete=False):
    post = visible_post(request, post_id)
    item = None
    if comment_id is not None:
        item = get_object_or_404(Comment, pk=comment_id, post=post)
        if item.author != request.user:
            return redirect('blog:post_detail', post_id)
    if delete and request.method == 'GET':
        return render(request, 'blog/comment.html', {'comment': item})
    form = CommentForm(request.POST or None, instance=item)
    if delete and request.method == 'POST':
        item.delete()
    elif form.is_valid():
        form.instance.author = request.user
        form.instance.post = post
        form.save()
    elif item:
        return render(request, 'blog/comment.html',
                      {'form': form, 'comment': item})
    return redirect('blog:post_detail', post_id)
