from django.conf import settings
from django.db import models
from django.db.models import Q


class FriendRequest(models.Model):
    PENDING, ACCEPTED, DECLINED = "pending", "accepted", "declined"
    STATUS_CHOICES = [(PENDING, "Pending"), (ACCEPTED, "Accepted"), (DECLINED, "Declined")]

    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="sent_requests", on_delete=models.CASCADE
    )
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="received_requests", on_delete=models.CASCADE
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("from_user", "to_user")

    def __str__(self):
        return f"{self.from_user} -> {self.to_user} ({self.status})"


class Friendship(models.Model):
    """Symmetric friendship. Always store user1_id < user2_id to avoid dupes."""

    user1 = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="friendships_as_user1", on_delete=models.CASCADE
    )
    user2 = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="friendships_as_user2", on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user1", "user2")

    @classmethod
    def create(cls, user_a, user_b):
        u1, u2 = sorted([user_a, user_b], key=lambda u: u.id)
        obj, _ = cls.objects.get_or_create(user1=u1, user2=u2)
        return obj

    @classmethod
    def are_friends(cls, user_a_id, user_b_id):
        return cls.objects.filter(
            Q(user1_id=user_a_id, user2_id=user_b_id)
            | Q(user1_id=user_b_id, user2_id=user_a_id)
        ).exists()

    @classmethod
    def for_user(cls, user_id):
        return cls.objects.filter(Q(user1_id=user_id) | Q(user2_id=user_id))
