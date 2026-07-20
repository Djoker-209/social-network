from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "first_name", "last_name"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserPublicSerializer(serializers.ModelSerializer):
    """Minimal public-facing user info, used in search results / friend lists."""

    profile_picture = serializers.SerializerMethodField()
    friendship_status = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "profile_picture", "friendship_status"]

    def get_profile_picture(self, obj):
        request = self.context.get("request")
        if obj.profile_picture and request:
            return request.build_absolute_uri(obj.profile_picture.url)
        return None

    def get_friendship_status(self, obj):
        """Returns 'self' | 'friends' | 'none' relative to the requesting user."""
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        if request.user.id == obj.id:
            return "self"
        from friends.models import Friendship

        is_friend = Friendship.objects.filter(
            models_q(request.user.id, obj.id)
        ).exists()
        return "friends" if is_friend else "none"


def models_q(user_a_id, user_b_id):
    from django.db.models import Q

    return Q(user1_id=user_a_id, user2_id=user_b_id) | Q(user1_id=user_b_id, user2_id=user_a_id)


class ProfileSerializer(serializers.ModelSerializer):
    profile_picture = serializers.SerializerMethodField(read_only=True)
    profile_picture_upload = serializers.ImageField(
        source="profile_picture", write_only=True, required=False
    )

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name",
            "bio", "profile_picture", "profile_picture_upload",
        ]
        read_only_fields = ["id", "username"]

    def get_profile_picture(self, obj):
        request = self.context.get("request")
        if obj.profile_picture and request:
            return request.build_absolute_uri(obj.profile_picture.url)
        return None
