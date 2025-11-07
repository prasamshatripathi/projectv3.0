# SmartResell - Second-hand Smartphone Marketplace

A full-featured Flask web application for buying and selling second-hand smartphones with AI-powered price prediction.

## Features

### User Management
- User registration and authentication (Sellers, Buyers, Admins)
- Password hashing and secure authentication
- Email verification support (ready for integration)
- Password reset functionality

### Listing Management
- Create phone listings with specifications
- AI-powered price prediction using Linear Regression
- Image upload support (1-5 images per listing)
- Listing status tracking (Pending, Approved, Rejected, Sold, Expired)
- Edit and delete listings

### Marketplace Features
- Browse all approved listings
- Advanced search and filtering (brand, price, RAM, storage)
- Sort by price or date
- Pagination support
- Purchase request system

### Admin Features
- Admin dashboard with statistics
- Approve/reject listings
- User management (suspend, activate, delete)
- Trust badge assignment
- Audit logging
- Transaction management

### Price Prediction
- Uses trained Linear Regression model
- Applies depreciation (10% per year)
- Battery health adjustment
- Custom price rounding

## Installation

### Prerequisites
- Python 3.7 or higher
- pip

### Setup Steps

1. **Clone the repository**
```bash
cd /Users/bhawanakc/Desktop/Project
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Initialize database**
The database will be created automatically when you first run the application.

5. **Create admin user**
```bash
python create_admin.py
```
Follow the prompts to create your first admin user.

6. **Run the application**
```bash
python app.py
```

Or using Flask directly:
```bash
flask run
```

The application will start on `http://127.0.0.1:5001` (or the port specified by the `PORT` environment variable).

## Project Structure

```
Project/
├── app/
│   ├── __init__.py          # Flask app factory and configuration
│   ├── models.py            # Database models
│   ├── forms.py             # WTForms forms
│   ├── routes.py            # Main routes
│   ├── auth.py              # Authentication routes
│   ├── listings.py          # Listing routes
│   ├── admin.py             # Admin routes
│   ├── utils.py             # Utility functions (price prediction)
│   ├── static/              # Static files
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   └── templates/           # Jinja2 templates
│       ├── base.html
│       ├── index.html
│       ├── auth/
│       ├── listings/
│       └── admin/
├── data/
│   ├── smartphone_price_predictor.pkl  # Trained ML model
│   └── Smartphones_cleaned_dataset.csv  # Training dataset
├── uploads/                 # User uploaded images (created automatically)
├── notebooks/
│   └── datamodel.ipynb     # Model training notebook
├── app.py                  # Application entry point
├── create_admin.py         # Script to create admin user
├── requirements.txt        # Python dependencies
├── REQUIREMENTS.md         # Detailed requirements specification
└── README.md              # This file
```

## Usage

### For Sellers
1. Register as a Seller
2. Login to your account
3. Click "Create Listing"
4. Fill in phone specifications
5. Upload images (optional but recommended)
6. Set your asking price
7. Submit for admin approval
8. Track listing status in "My Listings"

### For Buyers
1. Register as a Buyer
2. Browse listings on the homepage
3. Use filters to find phones matching your criteria
4. View listing details
5. Request purchase if interested

### For Admins
1. Login with admin credentials
2. Access Admin Dashboard
3. Approve/reject pending listings
4. Manage users and assign trust badges
5. View audit logs and transactions

## Database Models

- **User**: Stores user accounts (sellers, buyers, admins)
- **Listing**: Phone listings with specifications
- **ListingImage**: Images associated with listings
- **Transaction**: Purchase requests and completions
- **TrustBadge**: User reputation badges
- **AuditLog**: Admin action logs

## Configuration

### Environment Variables
- `SECRET_KEY`: Flask secret key (default: dev key)
- `DATABASE_URL`: Database connection string (default: SQLite)
- `PORT`: Server port (default: 5001)

### File Uploads
- Maximum file size: 16MB
- Allowed formats: JPG, JPEG, PNG, GIF
- Upload location: `uploads/listings/`

## API Endpoints

### Authentication
- `GET/POST /auth/register` - User registration
- `GET/POST /auth/login` - User login
- `GET /auth/logout` - User logout
- `GET/POST /auth/reset-password-request` - Request password reset

### Listings
- `GET /listings/browse` - Browse all listings
- `GET /listings/<id>` - View listing details
- `GET/POST /listings/create` - Create new listing
- `GET/POST /listings/<id>/edit` - Edit listing
- `POST /listings/<id>/delete` - Delete listing
- `GET /listings/my-listings` - Seller's listings
- `POST /listings/<id>/purchase` - Request purchase
- `POST /listings/predict-price` - Get price prediction (API)

### Admin
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/users` - Manage users
- `GET /admin/listings` - Manage listings
- `POST /admin/listings/<id>/approve` - Approve listing
- `POST /admin/listings/<id>/reject` - Reject listing
- `GET /admin/badges` - Manage trust badges
- `GET /admin/transactions` - View transactions
- `GET /admin/audit-logs` - View audit logs

## Price Prediction

The price prediction uses:
1. **Base Model**: Linear Regression trained on smartphone dataset
2. **Depreciation**: 10% value loss per year of use
3. **Battery Health**: Linear scaling (80% battery = 0.8x price)
4. **Rounding**: Custom rule (last 2 digits >= 50 round up, else round down)

## Security Features

- Password hashing with Werkzeug
- CSRF protection (Flask-WTF)
- SQL injection prevention (SQLAlchemy ORM)
- File upload validation
- Role-based access control
- Session management
- Audit logging

## Future Enhancements

- Email notification system integration
- Payment gateway integration
- In-app messaging
- Rating and review system
- Advanced analytics
- Mobile app (iOS/Android)
- Real-time notifications

## Troubleshooting

### Database Issues
If you encounter database errors, delete `smartresell.db` and restart the application to recreate tables.

### Image Upload Issues
Ensure the `uploads/` directory exists and has write permissions.

### Model Loading Issues
Ensure `data/smartphone_price_predictor.pkl` exists. If not, you may need to retrain the model using the notebook.

## License

This project is developed for educational purposes.

## Support

For issues or questions, please refer to the REQUIREMENTS.md file for detailed specifications.
