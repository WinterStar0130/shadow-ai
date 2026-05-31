/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,jsx}',
    './components/**/*.{js,jsx}',
  ],
  theme: {
    extend: {
      borderRadius: {
        '2.5xl': '18px',
      },
    },
  },
  plugins: [],
};
