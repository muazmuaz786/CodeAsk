from django.db import models
from user.models import User


class Question(models.Model):
    category_choices = [
        ("studies", "Studies"),
        ("finance", "Finance"),
        ("general", "General"),
        ("hr", "HR"),
        ("it", "IT"),
        ("legal", "Legal"),
        ("tax", "Tax"),
        ("religion", "Religion"),
    ]
    category = models.CharField(max_length=50, choices=category_choices)
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="question",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, blank=True, null=True)

    title = models.CharField(max_length=250)
    description = models.CharField(max_length=10000, blank=True)

    is_accepted = models.ForeignKey(
        'Answer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="accepted_answer"
    )

    has_edited = models.BooleanField(default=False)
    deleted = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.title


class question_Image(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(upload_to="images/", null=True, blank=True)

    def __str__(self) -> str:
        return f"Image for {self.question_id}"


class Answer(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="replyer"
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="answers"
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies'
    )

    title = models.CharField(max_length=250, blank=True)
    description = models.CharField(max_length=10000, blank=True)

    has_edited = models.BooleanField(default=False)
    deleted = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, blank=True, null=True)

    def __str__(self) -> str:
        return self.title


class Answer_Image(models.Model):
    answer = models.ForeignKey(
        Answer,
        on_delete=models.CASCADE,
        related_name="images"
    )
    image = models.ImageField(upload_to='images/', null=True, blank=True)

    def __str__(self) -> str:
        return f"Image for {self.answer_id}"
