import { useState } from "react";
import api from "../api/axios";

export default function Search() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    try {
      const { data } = await api.get("/auth/search/", { params: { q: query } });
      setResults(data.results || data); // handles paginated or plain list
    } finally {
      setLoading(false);
    }
  };

  const addFriend = async (userId) => {
    await api.post(`/friends/requests/${userId}/`);
    setResults((prev) =>
      prev.map((u) => (u.id === userId ? { ...u, friendship_status: "requested" } : u))
    );
  };

  return (
    <div className="search-page">
      <h2>Find friends</h2>
      <form onSubmit={handleSearch}>
        <input
          placeholder="Search by username or name"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button type="submit">Search</button>
      </form>

      {loading && <p>Searching...</p>}

      <ul className="user-results">
        {results.map((u) => (
          <li key={u.id} className="user-card">
            {u.profile_picture ? (
              <img src={u.profile_picture} alt={u.username} className="avatar-sm" />
            ) : (
              <div className="avatar-sm avatar-placeholder">{u.username[0].toUpperCase()}</div>
            )}
            <span>{u.username}</span>
            {u.friendship_status === "friends" ? (
              <button disabled>Friends</button>
            ) : u.friendship_status === "requested" ? (
              <button disabled>Requested</button>
            ) : (
              <button onClick={() => addFriend(u.id)}>Add friend</button>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
