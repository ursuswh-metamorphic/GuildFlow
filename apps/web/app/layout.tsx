import type { ReactNode } from "react";
import "./design-base.css";
import "./production.css";
export const metadata = {
  title: "GuildFlow — independent teams",
  description:
    "Agree on the work, preserve the evidence and settle each share.",
};
export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body data-edition="assembly">{children}</body>
    </html>
  );
}
