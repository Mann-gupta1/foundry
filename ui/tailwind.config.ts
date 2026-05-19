import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx}", "./components/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        foundry: {
          bg: "#0a0a0f",
          card: "#12121a",
          border: "#2a2a3a",
          accent: "#3b82f6",
          success: "#22c55e",
          warn: "#eab308",
          danger: "#ef4444",
        },
      },
      fontFamily: {
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
    },
  },
  plugins: [],
};
export default config;
