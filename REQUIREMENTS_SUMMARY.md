# SmartResell Platform - Requirements Summary

## Quick Reference Guide

### Core Features by Use Case

#### UC1: User Registration
**Key Requirements:**
- Email-based registration with validation
- Password strength requirements (8+ chars, mixed case, numbers, special chars)
- Email verification required
- Support for Seller, Buyer, and Admin roles
- Prevent duplicate registrations

#### UC2: User Login
**Key Requirements:**
- Email/password authentication
- Session management
- Account lockout after 5 failed attempts
- Password reset functionality
- Role-based dashboard redirect

#### UC3: List a Used Phone
**Key Requirements:**
- Mandatory fields: Brand, Model, RAM, Storage, Used time, Battery health, Condition, Images, Asking price
- Automatic AI price prediction during listing
- Listing status: "Pending Approval"
- Admin notification on submission
- Seller confirmation email

#### UC4: Price Prediction
**Key Requirements:**
- Use existing Linear Regression model
- Apply 10% depreciation per year
- Apply battery health factor (linear)
- Custom rounding (last 2 digits >= 50 round up)
- Display in NPR currency
- Show price breakdown

#### UC5: Track Listing Status
**Key Requirements:**
- Statuses: Pending, Approved, Rejected, Sold, Expired
- Status history with timestamps
- Seller dashboard for all listings
- Email notifications on status change
- Rejection reason display
- Auto-expire after 90 days

#### UC6: Browse Listings
**Key Requirements:**
- Filter by: Brand, Price, RAM, Storage, Condition
- Sort by: Price, Date, Relevance
- Pagination (20 per page)
- Search functionality
- Listing preview cards
- Detailed listing view

#### UC7: Confirm Purchase
**Key Requirements:**
- Purchase request system
- Seller accept/reject functionality
- Listing "Reserved" status
- Buyer receipt confirmation
- Transaction completion tracking
- Email notifications to both parties

#### UC8: Trust Badge Management
**Key Requirements:**
- Admin-assigned badges
- Badge types: Verified Seller, Top Rated, Trusted Buyer
- Badge display on profiles/listings
- Badge revocation capability
- Automatic badge assignment (optional)
- Badge history tracking

#### UC9: User Management (Admin)
**Key Requirements:**
- View all users with filters
- Suspend/delete user accounts
- Update user roles
- Audit logging
- User statistics display
- Email notifications to users

#### UC10: Listing Management (Admin)
**Key Requirements:**
- View all listings with status filter
- Approve/reject listings with reason
- Edit listing details
- Delete inappropriate listings
- Bulk actions support
- Seller notifications
- Audit logging

---

## Database Schema Summary

### Core Tables
1. **Users** - User accounts, authentication, roles
2. **Listings** - Phone listings with all specifications
3. **Listing_Images** - Image storage for listings
4. **Transactions** - Purchase requests and completions
5. **Trust_Badges** - User reputation badges
6. **Audit_Logs** - System activity tracking

---

## Technical Stack Recommendations

### Backend
- **Framework**: Flask (current)
- **Database**: PostgreSQL or MySQL
- **ORM**: SQLAlchemy
- **Authentication**: Flask-Login, Flask-JWT
- **File Upload**: Flask-Uploads or direct cloud storage

### Frontend
- **Framework**: Bootstrap 5 (current) + JavaScript
- **Templates**: Jinja2 (current)
- **AJAX**: jQuery (current) or Fetch API

### Additional Services
- **Email**: SendGrid/Mailgun/SMTP
- **Storage**: AWS S3 / Google Cloud Storage
- **Image Processing**: Pillow (Python)

---

## Priority Implementation Order

### Phase 1: Foundation (MVP)
1. User registration and login
2. Database setup
3. Basic listing creation
4. Price prediction integration
5. Admin listing approval

### Phase 2: Core Marketplace
1. Browse and search listings
2. Purchase request system
3. Listing status tracking
4. User dashboards

### Phase 3: Advanced Features
1. Trust badges
2. Admin user management
3. Enhanced filtering
4. Email notifications

### Phase 4: Polish
1. UI/UX improvements
2. Performance optimization
3. Analytics
4. Mobile responsiveness

---

## Key Non-Functional Requirements

### Performance
- Price prediction: < 2 seconds
- Page load: < 3 seconds
- Support 100+ concurrent users

### Security
- Password encryption (bcrypt)
- HTTPS required
- CSRF protection
- Input sanitization
- Role-based access control

### Usability
- Responsive design (mobile/tablet/desktop)
- Clear error messages
- Loading indicators
- Consistent UI/UX

---

## API Endpoints Summary

### Authentication
- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `POST /api/auth/verify-email`
- `POST /api/auth/reset-password`

### Listings
- `GET /api/listings` (browse with filters)
- `GET /api/listings/{id}` (details)
- `POST /api/listings` (create)
- `PUT /api/listings/{id}` (update)
- `GET /api/listings/my-listings` (seller's listings)
- `POST /api/listings/{id}/predict-price`

### Transactions
- `POST /api/transactions` (create purchase request)
- `PUT /api/transactions/{id}/accept`
- `PUT /api/transactions/{id}/confirm`

### Admin
- `GET /api/admin/users`
- `PUT /api/admin/users/{id}`
- `GET /api/admin/listings`
- `PUT /api/admin/listings/{id}/approve`
- `PUT /api/admin/listings/{id}/reject`
- `POST /api/admin/badges`

---

## Validation Rules

### Registration
- Email: Valid format, unique
- Password: 8+ chars, uppercase, lowercase, number, special char
- Phone: Valid format
- Name: Required, 2-100 chars

### Listing
- Brand: Must be in dataset
- Model: Must be in dataset for selected brand
- RAM: 2-16 GB
- Storage: 2-1024 GB
- Used time: 1-60 months
- Battery health: 0-100%
- Images: 1-5 images, max 5MB each
- Asking price: Positive number

---

## Status Workflows

### Listing Status Flow
```
Pending → Approved → Sold
       ↘ Rejected
       ↘ Expired (auto after 90 days)
```

### Transaction Status Flow
```
Requested → Accepted → Completed
         ↘ Rejected
         ↘ Cancelled
```

### User Account Status
```
Active → Suspended → Active (reinstated)
      ↘ Deleted (soft delete)
```

---

## Email Notifications Required

1. Registration verification
2. Password reset
3. Listing submitted confirmation
4. Listing approved/rejected
5. Purchase request received
6. Purchase request accepted/rejected
7. Purchase confirmed
8. Account status changes

---

## Security Checklist

- [ ] Password hashing (bcrypt)
- [ ] HTTPS enforcement
- [ ] CSRF tokens on forms
- [ ] SQL injection prevention (parameterized queries)
- [ ] XSS prevention (input sanitization)
- [ ] File upload validation
- [ ] Session security
- [ ] Rate limiting on auth endpoints
- [ ] Input validation on all endpoints
- [ ] Role-based access control
- [ ] Audit logging

---

## Testing Checklist

- [ ] Unit tests for utilities
- [ ] Unit tests for price prediction
- [ ] Integration tests for auth flow
- [ ] Integration tests for listing flow
- [ ] Integration tests for purchase flow
- [ ] UI tests for critical paths
- [ ] Performance tests
- [ ] Security tests
- [ ] User acceptance tests

---

## Deployment Checklist

- [ ] Environment variables configured
- [ ] Database migrations ready
- [ ] SSL certificate configured
- [ ] Email service configured
- [ ] File storage configured
- [ ] Monitoring set up
- [ ] Backup strategy in place
- [ ] Error logging configured
- [ ] Documentation updated

---

**For detailed requirements, see REQUIREMENTS.md**

