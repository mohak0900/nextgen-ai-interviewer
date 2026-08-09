/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#FFFFFF",
          900: "#F5F4F1",
          800: "#EAE8E2",
          700: "#DAD7CE",
          600: "#5C5A52",
        },
        signal: {
          DEFAULT: "#2957E0",
          dim: "#1E3FAE",
        },
        mint: "#1E9E74",
        coral: "#C93B2C",
        paper: "#17171A",
      },
      fontFamily: {
        display: ["'Fraunces'", "serif"],
        body: ["'Inter'", "system-ui", "sans-serif"],
        mono: ["'JetBrains Mono'", "ui-monospace", "monospace"],
      },
      borderRadius: {
        sm: "4px",
        md: "8px",
      },
    },
  },
  plugins: [],
};
