import type { ReactNode } from "react";
import "@astryxdesign/core/reset.css";
import "@astryxdesign/core/astryx.css";
import "@astryxdesign/theme-neutral/theme.css";
import "./design-base.css";
import "./production.css";
import "./dispatch.css";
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
