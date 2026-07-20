import { useEffect, useState } from "react";
import api from "../api/axios";

export default function Friends() {
  const [friends, setFriends] = useState([]);
  const [incoming, setIncoming] = useState([]);

  const load = async () => {
    const [friendsRes, incomingRes] = await Promise.all([
      api.get("/friends/"),
      api.get("/friends/requests/incoming/"),
    ]);
    setFriends(friendsRes.data.results || friendsRes.data);
    setIncoming(incomingRes.data);
  };

  useEffect(() => {
    load();
  }, []);

  const respond = async (requestId, action) => {
    await api.post(`/friends/requests/${requestId}/respond/`, { action });
    load();
  };

  const removeFriend = async (userId) => {
    await api.delete(`/friends/${userId}/`);
    load();
  };

  return (
    <div className="friends-page">
      <h2>Friend requests</h2>
      {incoming.length === 0 && <p>No pending requests.</p>}
      <ul className="user-results">
        {incoming.map((r) => (
          <li key={r.id} className="user-card">
            <span>{r.from_user.username}</span>
            <button onClick={() => respond(r.id, "accept")}>Accept</button>
            <button onClick={() => respond(r.id, "decline")}>Decline</button>
          </li>
        ))}
      </ul>

      <h2>My friends</h2>
      {friends.length === 0 && <p>No friends yet — try searching for someone!</p>}
      <ul className="user-results">
        {friends.map((f) => (
          <li key={f.id} className="user-card">
            <span>{f.username}</span>
            <button onClick={() => removeFriend(f.id)}>Remove</button>
          </li>
        ))}
      </ul>
    </div>
  );
}
