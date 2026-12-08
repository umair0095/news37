from django import forms

from .models import Comment


class CommentForm(forms.Form):
    body = forms.CharField(
        max_length=Comment.MAX_LENGTH,
        error_messages={"required": "Write a comment before posting."},
    )
    parent_id = forms.IntegerField(required=False)
