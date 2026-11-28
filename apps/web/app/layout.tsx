import type { ReactNode } from 'react';
export const metadata = {title: 'GuildFlow — foundation', description:'Aevum testnet development foundation. Design approval pending.'};
export default function RootLayout({children}:{children:ReactNode}) {
  return <html lang="en"><body>{children}</body></html>;
}
