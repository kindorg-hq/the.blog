from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from django.http import HttpResponseForbidden, HttpResponseNotAllowed, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render

from comments.forms import CommentForm
from comments.models import Comment
from posts.models import Post


def create_comment(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    if not request.user.is_authenticated:
        return HttpResponseForbidden("Login to comment")

    form = CommentForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("post_slug is required")

    post = get_object_or_404(Post, slug=form.cleaned_data.get("post_slug"))
    if not post.is_commentable:
        return render(
            request, "error.html", {
                "message": "Comments are disabled for this post"
            }
        )

    # by author, not by IP: behind the tunnel every visitor has the same IP
    comments_24h = Comment.objects.filter(
        author=request.user,
        created_at__gte=timezone.now() - timedelta(hours=24)
    ).count()
    if comments_24h >= settings.MAX_COMMENTS_PER_24H:
        return HttpResponseBadRequest(
            "You left enough comments for today, thank you, but please stop."
        )

    comment = Comment.objects.create(
        author=request.user,
        author_name=request.user.username,
        post=post,
        block=form.cleaned_data.get("block"),
        text=form.cleaned_data.get("text"),
        created_at=timezone.now(),
    )

    update_comment_count(post.id)

    if comment.block:
        response_template = "comments/partials/create-inline-comment-response.html"
    else:
        response_template = "comments/partials/create-comment-response.html"

    return render(request, response_template, {
        "post": post,
        "comment": comment,
        "block": comment.block,
    })


def update_comment_count(post_id):
    Post.objects.filter(id=post_id).update(
        comment_count=Comment.visible_objects().filter(post_id=post_id).count()
    )


def delete_comment(request, comment_id):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    if not request.user.is_superuser:
        return HttpResponseForbidden()

    comment = get_object_or_404(Comment, id=comment_id)
    comment.delete()
    update_comment_count(comment.post_id)

    return HttpResponse("☠️ Deleted")
