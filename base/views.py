from django.core.cache import cache
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Question, Answer
from .serializers import QuestionDetailSerializer, QuestionListSerializer, AnswerSerializer, QuestionWriteSerializer

from .pagination import StandardPagination

class QuestionViewSet(ModelViewSet):
    pagination_class = StandardPagination
    def get_queryset(self):
        if self.action == "list":
            return Question.objects.select_related("author")
        return Question.objects.select_related("author").prefetch_related(
            "images",
            "replyer__images",
            "replyer__author"
        )

    def get_serializer_class(self):
        if self.action in ["list"]:
            return QuestionListSerializer
        elif self.action in ["create", "update", "partial_update"]:
            return QuestionWriteSerializer
        return QuestionDetailSerializer

    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "updated_at"]
    cache_timeout = 60 * 60  # 1 hour

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request and self.action in {"create", "update", "partial_update"}:
            context["question_images"] = self.request.FILES.getlist("images")
        return context

    def retrieve(self, request, *args, **kwargs):
        question_id = kwargs.get(self.lookup_field or "pk") or kwargs.get("pk")
        if question_id is None:
            return super().retrieve(request, *args, **kwargs)
        cache_key = f"question:{question_id}"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached, status=status.HTTP_200_OK)

        response = super().retrieve(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=self.cache_timeout)
        return response

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()  # serializer uses request.user from context
        self._clear_cache(serializer.instance.id)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        self._clear_cache(instance.id)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        question_id = instance.id
        self.perform_destroy(instance)
        self._clear_cache(question_id)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def perform_destroy(self, instance):
        # Soft delete to mirror existing behavior.
        instance.deleted = True
        instance.save()

    def _clear_cache(self, question_id: int):
        cache.delete(f"question:{question_id}")

class AnswerViewSet(ModelViewSet):
    pagination_class = StandardPagination
    def get_queryset(self):
        qs = Answer.objects.select_related("author", "question").prefetch_related("images")

        question_id = self.request.query_params.get("question")
        if question_id:
            qs = qs.filter(question_id=question_id)

        return qs

    serializer_class = AnswerSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "updated_at"]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request and self.action in {"create", "update", "partial_update"}:
            context["images"] = self.request.FILES.getlist("images")
        return context

    def perform_destroy(self, instance):
        # Soft delete to mirror existing behavior.
        instance.deleted = True
        instance.save()
