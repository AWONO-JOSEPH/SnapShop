# Snapshop UI - Project Structure Overview

## Project Root Directory
```
.
├── .venv/                  # Python virtual environment
├── server/                 # Django backend application
└── Snapshop-APP/           # React frontend application
```

## Backend (server/) Structure

### Main Django Project
```
server/
├── api/                    # Main Django project configuration
│   ├── __init__.py
│   ├── asgi.py             # ASGI configuration
│   ├── settings.py         # Django settings
│   ├── urls.py             # Main URL routing
│   └── wsgi.py             # WSGI configuration
├── app/                    # Main application
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   └── migrations/
├── authentication/         # User authentication system
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── decorators.py
│   ├── models.py
│   ├── permissions.py
│   ├── serialisers.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── templates/          # Email templates
│   └── migrations/
├── example/                # Example application
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── urls.py
│   ├── views.py
├── marketplaces/           # Marketplace functionality
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── api/
│   ├── migrations/
│   └── user_pictures/
├── media/                  # Media files storage
│   ├── product_images/     # Product images
│   └── profile_pictures/   # User profile pictures
├── manage.py               # Django management script
├── requirements.txt        # Python dependencies
├── package.json            # Node.js dependencies
├── vercel.json             # Vercel deployment configuration
├── .gitignore
├── README.md
└── db.sqlite3              # Development database
```

### Key Backend Components

1. **Authentication System** (`server/authentication/`)
   - User models with profile information
   - Custom decorators and permissions
   - Email templates for password reset
   - Multiple migrations for user model evolution

2. **Marketplace Functionality** (`server/marketplaces/`)
   - Product models and serializers
   - Views for marketplace operations
   - Separate API structure

3. **Main Application** (`server/app/`)
   - Core application functionality
   - Models, serializers, and views

## Frontend (Snapshop-APP/Snapshop/) Structure

```
Snapshop-APP/Snapshop/
├── public/                 # Static assets
│   └── vite.svg
├── src/
│   ├── assets/             # Images and media files
│   ├── components/         # React components
│   │   ├── LandingComponents/  # Landing page components
│   │   ├── LandingStyles/      # Landing page styles
│   │   ├── store/              # Redux store
│   │   └── ComponentStyles/    # Component CSS files
│   ├── modals/             # Modal components
│   ├── pages/              # Page components
│   ├── PagesStyle/         # Page-specific styles
│   ├── App.css             # Main app styles
│   ├── App.jsx             # Main app component
│   ├── index.css           # Global styles
│   └── main.jsx            # Entry point
├── index.html              # HTML template
├── package.json            # Dependencies
├── vite.config.js          # Vite configuration
├── tailwind.config.js      # Tailwind CSS configuration
├── postcss.config.js       # PostCSS configuration
├── eslint.config.js        # ESLint configuration
├── .env                    # Environment variables
├── .gitignore
└── README.md
```

### Key Frontend Components

1. **Components Structure**
   - Landing page components (Hero, Features, Sidebar, etc.)
   - Store components with Redux integration
   - Reusable UI components (Header, Footer, etc.)

2. **Pages**
   - Home, Login, Registration
   - Profile and Sell pages
   - Articles (Bought/Sold) pages
   - Contact and other specialized pages

3. **State Management**
   - Redux store implementation
   - API integration files for authentication, products, users, etc.

4. **Styling**
   - Component-specific CSS files
   - Page-specific styling
   - Tailwind CSS configuration

## Key Technologies

### Backend
- Django (Python web framework)
- Django REST Framework
- SQLite (development database)
- Vercel deployment

### Frontend
- React (JavaScript library)
- Vite (Build tool)
- Tailwind CSS (Styling framework)
- Redux (State management)

## Project Architecture Overview

```mermaid
graph TD
    A[Client - React Frontend] --> B[API Layer]
    B --> C[Django Backend]
    C --> D[Authentication Module]
    C --> E[Marketplace Module]
    C --> F[Main App Module]
    D --> G[User Database]
    E --> H[Product Database]
    F --> I[Core Functionality]
    J[Media Storage] --> K[Product Images]
    J --> L[Profile Pictures]
```

## Notable Features

1. **Authentication System**
   - User registration and login
   - Profile management
   - Password reset functionality

2. **Marketplace Functionality**
   - Product listing and management
   - Seller and buyer interactions
   - Product image handling

3. **Frontend Features**
   - Responsive design with Tailwind CSS
   - State management with Redux
   - Component-based architecture
   - Landing page with multiple sections

## Development Setup

1. Backend:
   - Python virtual environment
   - Django development server
   - SQLite database

2. Frontend:
   - Node.js and npm
   - Vite development server
   - Tailwind CSS

This structure represents a full-stack e-commerce application with a Django backend and React frontend, organized into modular components for maintainability and scalability.