import { useState } from "react";
import Dashboard from "./components/Dashboard";
import Upload from "./components/Upload";
import type { Profile } from "./types";

export default function App() {
  const [profile, setProfile] = useState<Profile | null>(null);

  return profile ? (
    <Dashboard profile={profile} onReset={() => setProfile(null)} />
  ) : (
    <Upload onLoaded={setProfile} />
  );
}
