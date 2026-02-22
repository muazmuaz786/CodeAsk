from rest_framework import serializers
from .models import Question, Answer, question_Image, Answer_Image

class QuestionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = [
            "id",
            "category",
            "title",
            "description",
        ]
        read_only_fields = ["id"]
    def create(self, validated_data):
        request = self.context["request"]
        user = request.user

        question = Question.objects.create(
            author=user,
            category=validated_data["category"],
            title=validated_data["title"],
            description=validated_data.get("description", ""),
        )

        question_images = self.context.get("question_images")
        if question_images is not None:
            for image in question_images:
                question_Image.objects.create(
                    question=question,
                    image=image
                )

        return question
    def update(self, instance, validated_data):
        instance.title = validated_data.get("title", instance.title)
        instance.description = validated_data.get("description", instance.description)
        if "category" in validated_data:
            instance.category = validated_data["category"]

        question_images = self.context.get("question_images", [])
        if question_images is not None:
            instance.images.all().delete()
            for image in question_images:
                question_Image.objects.create(
                    question=instance,
                    image=image
                )

        instance.has_edited = True
        instance.save()
        return instance
    

class AnswerSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    images = serializers.SerializerMethodField()

    class Meta:
        model = Answer
        fields = ["id", "question", "author", "title", "description", "has_edited", "deleted", "images"]

    def create(self, validated_data):
        request = self.context["request"]
        user = request.user

        answer = Answer.objects.create(
            question=validated_data["question"],
            author=user,
            title=validated_data.get("title", ""),
            description=validated_data.get("description", "")
        )
        images = self.context.get("images", [])
        for image in images:
            Answer_Image.objects.create(
                answer=answer,
                image=image
            )


        return answer
    
    def update(self, instance, validated_data):
        instance.title = validated_data.get("title", instance.title)
        instance.description = validated_data.get("description", instance.description)

        images = self.context.get("images")

        if images is not None:
            instance.images.all().delete()
            for image in images:
                Answer_Image.objects.create(
                    answer=instance,
                    image=image
                )

        instance.has_edited = True
        instance.save()
        return instance
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        if instance.deleted:
            representation["description"] = "This answer has been deleted."
            return representation
        return representation

    def get_images(self, obj):
        images = obj.images.all()
        return [image.image.url for image in images]
    




class QuestionListSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Question
        fields = [
            "id",
            "title",
            "author"
        ]

class QuestionDetailSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    images = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = [
            "id",
            "author",
            "category",
            "created_at",
            "updated_at",
            "title",
            "description",
            "is_accepted",
            "has_edited",
            "deleted",
            "images",
        ]

    def get_images(self, obj):
        images = obj.images.all()
        return [image.image.url for image in images]