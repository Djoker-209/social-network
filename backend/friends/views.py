from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import UserPublicSerializer

from .models import FriendRequest, Friendship
from .serializers import FriendRequestSerializer

User = get_user_model()


class SendFriendRequestView(APIView):
    """POST /api/friends/requests/<user_id>/ -- send (or the reverse: auto-accept)."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, user_id):
        if request.user.id == user_id:
            return Response({"detail": "You can't add yourself."}, status=400)

        to_user = get_object_or_404(User, id=user_id)

        if Friendship.are_friends(request.user.id, to_user.id):
            return Response({"detail": "Already friends."}, status=400)

        # If the other user already sent us a request, accept it instead of duplicating.
        reverse_req = FriendRequest.objects.filter(
            from_user=to_user, to_user=request.user, status=FriendRequest.PENDING
        ).first()
        if reverse_req:
            reverse_req.status = FriendRequest.ACCEPTED
            reverse_req.save()
            Friendship.create(request.user, to_user)
            return Response({"detail": "Friend request accepted.", "status": "friends"})

        req, created = FriendRequest.objects.get_or_create(
            from_user=request.user, to_user=to_user,
            defaults={"status": FriendRequest.PENDING},
        )
        if not created and req.status == FriendRequest.DECLINED:
            req.status = FriendRequest.PENDING
            req.save()

        return Response(FriendRequestSerializer(req).data, status=status.HTTP_201_CREATED)


class RespondFriendRequestView(APIView):
    """POST /api/friends/requests/<request_id>/respond/  body: {"action": "accept"|"decline"}"""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, request_id):
        friend_request = get_object_or_404(
            FriendRequest, id=request_id, to_user=request.user, status=FriendRequest.PENDING
        )
        action = request.data.get("action")
        if action == "accept":
            friend_request.status = FriendRequest.ACCEPTED
            friend_request.save()
            Friendship.create(friend_request.from_user, friend_request.to_user)
        elif action == "decline":
            friend_request.status = FriendRequest.DECLINED
            friend_request.save()
        else:
            return Response({"detail": "action must be 'accept' or 'decline'."}, status=400)

        return Response(FriendRequestSerializer(friend_request).data)


class IncomingFriendRequestsView(APIView):
    """GET /api/friends/requests/incoming/"""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        qs = FriendRequest.objects.filter(
            to_user=request.user, status=FriendRequest.PENDING
        ).select_related("from_user", "to_user")
        return Response(FriendRequestSerializer(qs, many=True).data)


class FriendListView(APIView):
    """GET /api/friends/ -- list current user's friends."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        friendships = Friendship.for_user(request.user.id).select_related("user1", "user2")
        friends = [
            (f.user2 if f.user1_id == request.user.id else f.user1) for f in friendships
        ]
        serializer = UserPublicSerializer(friends, many=True, context={"request": request})
        return Response(serializer.data)


class RemoveFriendView(APIView):
    """DELETE /api/friends/<user_id>/"""

    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, user_id):
        from django.db.models import Q

        deleted, _ = Friendship.objects.filter(
            Q(user1_id=request.user.id, user2_id=user_id)
            | Q(user1_id=user_id, user2_id=request.user.id)
        ).delete()
        if not deleted:
            return Response({"detail": "Not friends."}, status=404)
        return Response(status=status.HTTP_204_NO_CONTENT)
