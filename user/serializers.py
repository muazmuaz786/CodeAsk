from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import serializers
from user.models import User

class UserSerializer(serializers.ModelSerializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "username",
            "password",
            "role",
            "first_name",
            "last_name",
            "full_name",
            "date_joined",
            "profile_picture",
            "date_of_birth",
        ]
        read_only_fields = ["date_joined", "role"]

    def create(self, validated_data):
        if validated_data.get("role") == "admin":
            raise serializers.ValidationError(
                "The Admin role must be created by an admin user, not via this serializer."
            )

        user = User.objects.create_user(
            username=validated_data["username"],
            password=validated_data["password"],
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
            full_name=validated_data.get("full_name", ""),
            profile_picture=validated_data.get("profile_picture"),
            date_of_birth=validated_data.get("date_of_birth"),
        )
        return user

    def update(self, instance, validated_data):
        instance.profile_picture = validated_data.get(
            "profile_picture", instance.profile_picture
        )
        instance.username = validated_data.get("username", instance.username)
        instance.last_name = validated_data.get("last_name", instance.last_name)
        instance.first_name = validated_data.get("first_name", instance.first_name)
        instance.full_name = validated_data.get("full_name", instance.full_name)
        instance.date_of_birth = validated_data.get(
            "date_of_birth", instance.date_of_birth
        )
        instance.save()
        return instance

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation.pop("password", None)

        display_name = instance.full_name or f"{instance.first_name} {instance.last_name}".strip()
        representation["full_name"] = display_name.strip()
        representation["profile_picture"] = (
            instance.profile_picture.url if instance.profile_picture else None
        )
        return representation


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            username=attrs["username"],
            password=attrs["password"]
        )

        if not user:
            raise serializers.ValidationError("invalid username or password")

        attrs["user"] = user

        user.last_login = timezone.now()
        user.save()
        
        return attrs
