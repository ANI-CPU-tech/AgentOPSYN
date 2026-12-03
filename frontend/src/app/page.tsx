import { redirect } from "next/navigation";

export default function Home() {
  // The dashboard sends signed-out people to the login page.
  redirect("/dashboard");
}
