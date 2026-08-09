import "../styles/globals.css";
import Navigation from "../components/Navigation";

export const metadata = {
  title: "HERBUDDY — AI-Powered Women's Healthcare Platform",
  description: "Track cycles, monitor symptoms, assess health risks, and receive personalized wellness tips.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <div className="app-container">
          <main className="main-content">
            {children}
          </main>
          <Navigation />
        </div>
      </body>
    </html>
  );
}
