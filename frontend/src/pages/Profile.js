import { useRef, useState } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

export default function Profile() {
  const { user, setUser } = useAuth();
  const fileInput = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");

  if (!user) return <p>Loading profile...</p>;

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("profile_picture_upload", file);

    setUploading(true);
    setMessage("");
    try {
      const { data } = await api.patch("/auth/me/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setUser(data);
      setMessage("Profile picture updated!");
    } catch {
      setMessage("Upload failed. Try a smaller image (jpg/png).");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="profile-page">
      <h2>My Profile</h2>
      <div className="avatar-wrap">
        {user.profile_picture ? (
          <img src={user.profile_picture} alt="Profile" className="avatar" />
        ) : (
          <div className="avatar avatar-placeholder">{user.username[0].toUpperCase()}</div>
        )}
      </div>
      <button onClick={() => fileInput.current.click()} disabled={uploading}>
        {uploading ? "Uploading..." : "Change profile picture"}
      </button>
      <input
        type="file"
        accept="image/*"
        ref={fileInput}
        onChange={handleFileChange}
        style={{ display: "none" }}
      />
      {message && <p>{message}</p>}

      <dl>
        <dt>Username</dt><dd>{user.username}</dd>
        <dt>Email</dt><dd>{user.email}</dd>
      </dl>
    </div>
  );
}
