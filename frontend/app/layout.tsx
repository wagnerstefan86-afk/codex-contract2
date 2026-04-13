export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="de">
      <body style={{ fontFamily: 'Arial, sans-serif', margin: 24, background: '#f5f7fb' }}>{children}</body>
    </html>
  );
}
