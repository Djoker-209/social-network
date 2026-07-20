from django.urls import path

from .views import (
    FriendListView,
    IncomingFriendRequestsView,
    RemoveFriendView,
    RespondFriendRequestView,
    SendFriendRequestView,
)

urlpatterns = [
    path("friends/", FriendListView.as_view(), name="friend-list"),
    path("friends/<int:user_id>/", RemoveFriendView.as_view(), name="friend-remove"),
    path("friends/requests/incoming/", IncomingFriendRequestsView.as_view(), name="friend-requests-incoming"),
    path("friends/requests/<int:user_id>/", SendFriendRequestView.as_view(), name="friend-request-send"),
    path("friends/requests/<int:request_id>/respond/", RespondFriendRequestView.as_view(), name="friend-request-respond"),
]
