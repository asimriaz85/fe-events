# Jazz Store - Simple Checkout App

A simple e-commerce React application with product listing, shopping cart, and checkout functionality.

## Features

- Product listing page with 6 sample products
- Add to cart functionality
- Shopping cart with quantity controls
- Remove items from cart
- Checkout form with validation
- Responsive design for mobile and desktop
- Clean and modern UI

## Tech Stack

- React 19
- Vite
- CSS3

## Getting Started

### Prerequisites

- Node.js (v18 or higher recommended)
- npm or yarn

### Installation

1. Clone the repository
2. Install dependencies:

```bash
npm install
```

3. Start the development server:

```bash
npm run dev
```

4. Open your browser and navigate to `http://localhost:5173`

## Docker Deployment

### Using Docker Compose (Recommended)

1. Make sure you have Docker and Docker Compose installed
2. Build and run the container:

```bash
docker-compose up -d
```

3. Open your browser and navigate to `http://localhost:3000`

4. To stop the container:

```bash
docker-compose down
```

5. To rebuild after code changes:

```bash
docker-compose up -d --build
```

### Using Docker directly

1. Build the image:

```bash
docker build -t jazz-store .
```

2. Run the container:

```bash
docker run -d -p 3000:80 --name jazz-store-app jazz-store
```

3. Open your browser and navigate to `http://localhost:3000`

## Deployment

### Deploy to Vercel (Recommended)

1. Install Vercel CLI:
```bash
npm install -g vercel
```

2. Deploy:
```bash
vercel
```

Or simply connect your GitHub repository to Vercel for automatic deployments.

### Deploy to Heroku

1. Install Heroku CLI and login:
```bash
heroku login
```

2. Create a new Heroku app:
```bash
heroku create your-app-name
```

3. Add a static buildpack:
```bash
heroku buildpacks:add heroku/nodejs
```

4. Create a `static.json` file in the root directory:
```json
{
  "root": "dist/",
  "routes": {
    "/**": "index.html"
  }
}
```

5. Add a start script to package.json:
```json
"scripts": {
  "start": "vite preview --port $PORT --host"
}
```

6. Deploy:
```bash
git push heroku main
```

## Form Validation

The checkout form includes validation for:

- Name: Required
- Email: Required and valid format
- Phone: Required, 10 digits
- Address: Required
- City: Required
- ZIP Code: Required, 5 digits
- Card Number: Required, 16 digits

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build locally
- `npm run lint` - Run ESLint

## Project Structure

```
simple_checkout_app/
├── src/
│   ├── components/
│   │   ├── ProductList.jsx
│   │   ├── Cart.jsx
│   │   └── Checkout.jsx
│   ├── App.jsx
│   ├── App.css
│   └── main.jsx
├── public/
├── index.html
├── package.json
└── vercel.json
```

## License

MIT
