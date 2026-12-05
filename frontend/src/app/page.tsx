import { redirect } from "next/navigation";

// The app opens straight into the NYU campus simulator.
export default function Home() {
  redirect("/campus");
}
