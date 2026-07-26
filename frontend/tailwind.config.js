/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        // 提交状态颜色
        status: {
          accepted: '#16a34a',
          wrong: '#dc2626',
          compile: '#ea580c',
          runtime: '#9333ea',
          tle: '#ca8a04',
          pending: '#64748b',
        },
      },
    },
  },
  plugins: [],
}
