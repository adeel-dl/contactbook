# Vehicle User React Web App

A React web application for managing vehicle users, built with React Router and Vite.

## Features

- 🔐 **JWT Authentication** - Secure login with token-based authentication
- 📱 **Vehicle User Management** - Create, read, update, and delete vehicle users
- 🔍 **Search Functionality** - Search by name, email, mobile number, or vehicle number
- 📄 **Pagination** - Efficient loading of large datasets
- 🎨 **Modern UI** - Clean and responsive web interface
- ✅ **Form Validation** - Client-side validation for all inputs
- 💾 **Token Storage** - Secure token storage using localStorage

## Prerequisites

- Node.js (v16 or higher)
- npm or yarn

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
# or
yarn install
```

## Configuration

1. Update API configuration in `src/config.js`:
   - Default development URL: `http://localhost:8000`
   - Update for production: `https://your-production-api.com`
   - Make sure your Django backend is running and accessible

2. Ensure CORS is configured in Django settings to allow your frontend origin

## Running the App

### Development Mode

```bash
npm run dev
# or
yarn dev
```

This will start the Vite development server at `http://localhost:3000` (or the next available port).

The app will automatically reload when you make changes to the code.

### Build for Production

```bash
npm run build
# or
yarn build
```

This creates an optimized production build in the `dist` directory.

### Preview Production Build

```bash
npm run preview
# or
yarn preview
```

## Project Structure

```
frontend/
├── index.html              # HTML entry point
├── vite.config.js         # Vite configuration
├── src/
│   ├── main.jsx           # React entry point
│   ├── App.jsx            # Main app component
│   ├── index.css          # Global styles
│   ├── config.js          # API configuration
│   ├── navigation/
│   │   ├── AppNavigator.jsx    # Navigation setup
│   │   └── AppNavigator.css
│   ├── screens/
│   │   ├── LoginScreen.jsx     # Login screen
│   │   ├── LoginScreen.css
│   │   ├── VehicleUserListScreen.jsx  # List/search screen
│   │   ├── VehicleUserListScreen.css
│   │   ├── AddVehicleUserScreen.jsx   # Add new user screen
│   │   ├── AddVehicleUserScreen.css
│   │   ├── EditVehicleUserScreen.jsx   # Edit user screen
│   │   └── EditVehicleUserScreen.css
│   ├── services/
│   │   └── api.js         # API service layer
│   └── contexts/
│       └── AuthContext.jsx     # Authentication context
└── package.json
```

## API Integration

The app connects to the Django REST API backend:
- **Base URL**: Configured in `src/config.js`
- **Authentication**: JWT tokens stored in localStorage
- **Endpoints**:
  - `POST /api/token/` - Login
  - `GET /api/vehicle-users/` - List/search users
  - `POST /api/vehicle-users/` - Create user
  - `GET /api/vehicle-users/{id}/` - Get user details
  - `PATCH /api/vehicle-users/{id}/` - Update user
  - `DELETE /api/vehicle-users/{id}/` - Delete user

## Features in Detail

### Authentication
- JWT token-based authentication
- Automatic token refresh on expiration
- Token storage using localStorage
- Auto-redirect to login on authentication failure

### Vehicle User Management
- List all vehicle users with pagination
- Search across all fields (name, email, mobile, vehicle number)
- Create new vehicle users with validation
- Edit existing vehicle users
- Delete vehicle users with confirmation
- Load more functionality for pagination

### Form Validation
- Name: Required
- Email: Required, valid email format
- Mobile Number: Required, 7-15 digits
- Vehicle Number: Required, alphanumeric, 4-15 characters

## Development Tips

1. **Hot Module Replacement**: Changes automatically reload in the browser
2. **Debugging**: Use browser DevTools for debugging
3. **Network**: Check Network tab for API requests/responses
4. **Console**: Check browser console for errors and logs

## Troubleshooting

### Connection Issues
- Ensure Django backend is running on port 8000
- Check API_BASE_URL in `src/config.js` matches your backend URL
- Verify CORS settings in Django allow your frontend origin (`http://localhost:3000`)

### Authentication Issues
- Verify username/password are correct
- Check Django backend logs for authentication errors
- Ensure JWT tokens are being generated correctly
- Clear localStorage if tokens are corrupted

### Build Issues
- Delete node_modules and reinstall: `rm -rf node_modules && npm install`
- Check Node.js version compatibility
- Clear Vite cache: `rm -rf node_modules/.vite`

## License

This project is part of the Vehicle User Management System.
