/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        "ghost-blue": "#38bdf8",
        "neon-green": "#22d3ee",
      },
    },
  },
  plugins: [],
};
