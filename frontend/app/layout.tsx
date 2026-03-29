import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'Synapse AI - Enterprise Engine',
  description: 'Autonomous Enterprise Decision Engine',
};

import { Sidebar } from '@/components/Sidebar';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark min-h-screen bg-[#02050f] text-slate-50 antialiased">
      <body className={inter.className}>
        <div className="flex bg-[#02050f] min-h-screen relative overflow-x-hidden">
          <Sidebar />
          <main className="flex-1 ml-64 min-w-0 transition-all">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
