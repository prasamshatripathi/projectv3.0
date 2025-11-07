# SmartResell Platform - Requirements Specification

## Document Information
- **Project**: SmartResell - Second-hand Smartphone Marketplace
- **Version**: 1.0
- **Date**: 2024
- **Status**: Draft

---

## 1. Introduction

### 1.1 Purpose
This document specifies the functional and non-functional requirements for the SmartResell platform, a web-based marketplace for buying and selling second-hand smartphones with AI-powered price prediction.

### 1.2 Scope
The system will support three types of users:
- **Sellers**: List phones for sale with AI price guidance
- **Buyers**: Browse, search, and purchase phones
- **Admins**: Manage users, listings, and platform operations

### 1.3 Current State
The existing application provides a basic price estimation tool. This requirements document outlines the expansion to a full marketplace platform.

---

## 2. Functional Requirements

### 2.1 User Management

#### FR-UC1.1: User Registration
**Use Case**: UC1 - Register

**Requirements**:
- **FR-UC1.1.1**: System shall allow users to register with email, password, full name, phone number, and user type (Seller/Buyer)
- **FR-UC1.1.2**: System shall validate email format and ensure email uniqueness
- **FR-UC1.1.3**: System shall require password with minimum 8 characters, containing at least one uppercase, one lowercase, one number, and one special character
- **FR-UC1.1.4**: System shall send email verification link upon registration
- **FR-UC1.1.5**: System shall store user information securely in database
- **FR-UC1.1.6**: System shall assign default role (Seller or Buyer) based on user selection
- **FR-UC1.1.7**: System shall prevent duplicate email registrations

**Input**: Email, password, full name, phone number, user type
**Output**: User account created, verification email sent
**Pre-condition**: Valid email address
**Post-condition**: User registered and pending email verification

---

#### FR-UC2.1: User Login
**Use Case**: UC2 - Login

**Requirements**:
- **FR-UC2.1.1**: System shall authenticate users using email and password
- **FR-UC2.1.2**: System shall verify email is confirmed before allowing login
- **FR-UC2.1.3**: System shall implement session management with secure tokens
- **FR-UC2.1.4**: System shall support "Remember Me" functionality (optional)
- **FR-UC2.1.5**: System shall lock account after 5 failed login attempts for 30 minutes
- **FR-UC2.1.6**: System shall provide password reset functionality via email
- **FR-UC2.1.7**: System shall redirect users to appropriate dashboard based on role (Seller/Buyer/Admin)

**Input**: Email, password
**Output**: User session created, redirect to dashboard
**Pre-condition**: User account exists and email verified
**Post-condition**: User logged in with active session

---

### 2.2 Listing Management

#### FR-UC3.1: Create Phone Listing
**Use Case**: UC3 - List a Used Phone

**Requirements**:
- **FR-UC3.1.1**: System shall allow logged-in sellers to create new phone listings
- **FR-UC3.1.2**: System shall require the following mandatory fields:
  - Brand (from dataset)
  - Model (from dataset, populated based on brand)
  - RAM capacity (GB)
  - Internal storage (GB)
  - Used time (months, 1-60)
  - Battery health (%)
  - Condition description (text)
  - Phone images (minimum 1, maximum 5)
  - Asking price (NPR)
- **FR-UC3.1.3**: System shall automatically generate AI price prediction during listing creation
- **FR-UC3.1.4**: System shall display predicted price alongside asking price for comparison
- **FR-UC3.1.5**: System shall allow seller to adjust asking price based on prediction
- **FR-UC3.1.6**: System shall save listing with status "Pending Approval"
- **FR-UC3.1.7**: System shall send notification to admin when new listing is submitted
- **FR-UC3.1.8**: System shall send confirmation email to seller upon submission

**Input**: Phone specifications, images, asking price
**Output**: Listing created with pending status, price prediction displayed
**Pre-condition**: Seller logged in, phone details ready
**Post-condition**: Listing created, sent for admin approval

---

#### FR-UC4.1: Price Prediction
**Use Case**: UC4 - Provide Predicted Price

**Requirements**:
- **FR-UC4.1.1**: System shall use existing Linear Regression model for price prediction
- **FR-UC4.1.2**: System shall apply depreciation calculation (10% per year of use)
- **FR-UC4.1.3**: System shall apply battery health factor (linear scaling)
- **FR-UC4.1.4**: System shall round price using custom rounding rule (last 2 digits >= 50 round up, else round down)
- **FR-UC4.1.5**: System shall display predicted price in NPR currency
- **FR-UC4.1.6**: System shall show price prediction breakdown (base price, depreciation, battery adjustment)
- **FR-UC4.1.7**: System shall allow price prediction to be recalculated if seller changes specifications

**Input**: Brand, model, RAM, storage, used time, battery health
**Output**: Predicted price in NPR
**Pre-condition**: Phone details submitted
**Post-condition**: AI price suggestion displayed

---

#### FR-UC5.1: Track Listing Status
**Use Case**: UC5 - Track Listing Status

**Requirements**:
- **FR-UC5.1.1**: System shall display listing status: Pending, Approved, Rejected, Sold, Expired
- **FR-UC5.1.2**: System shall show status history with timestamps
- **FR-UC5.1.3**: System shall allow sellers to view all their listings in a dashboard
- **FR-UC5.1.4**: System shall send email notifications when listing status changes
- **FR-UC5.1.5**: System shall display rejection reason if listing is rejected
- **FR-UC5.1.6**: System shall allow sellers to edit pending/rejected listings
- **FR-UC5.1.7**: System shall automatically mark listings as "Expired" after 90 days if not sold

**Input**: Listing ID
**Output**: Current status and history
**Pre-condition**: Seller has at least one listing
**Post-condition**: Seller can view listing status anytime

---

### 2.3 Browsing and Search

#### FR-UC6.1: Browse Listings
**Use Case**: UC6 - Browse Listing

**Requirements**:
- **FR-UC6.1.1**: System shall display all approved listings in browse view
- **FR-UC6.1.2**: System shall support filtering by:
  - Brand
  - Price range (min-max)
  - RAM capacity
  - Storage capacity
  - Condition
  - Location (if implemented)
- **FR-UC6.1.3**: System shall support sorting by:
  - Price (low to high, high to low)
  - Date posted (newest first, oldest first)
  - Relevance (if search implemented)
- **FR-UC6.1.4**: System shall implement pagination (20 listings per page)
- **FR-UC6.1.5**: System shall display listing preview with thumbnail, brand, model, price, condition
- **FR-UC6.1.6**: System shall allow buyers to view detailed listing page
- **FR-UC6.1.7**: System shall show seller contact information on listing detail page
- **FR-UC6.1.8**: System shall support search by brand name, model name, or keywords

**Input**: Filter criteria, sort options, page number
**Output**: Filtered and sorted listings
**Pre-condition**: Buyer logged in or browsing, active listings available
**Post-condition**: Buyer views filtered listings matching criteria

---

### 2.4 Purchase Management

#### FR-UC7.1: Confirm Purchase
**Use Case**: UC7 - Confirm Purchase

**Requirements**:
- **FR-UC7.1.1**: System shall allow buyers to initiate purchase request
- **FR-UC7.1.2**: System shall send purchase request notification to seller
- **FR-UC7.1.3**: System shall allow seller to accept or reject purchase request
- **FR-UC7.1.4**: System shall mark listing as "Reserved" when purchase request is accepted
- **FR-UC7.1.5**: System shall allow buyer to confirm receipt of phone after delivery
- **FR-UC7.1.6**: System shall update listing status to "Sold" upon buyer confirmation
- **FR-UC7.1.7**: System shall send confirmation emails to both buyer and seller
- **FR-UC7.1.8**: System shall record transaction completion timestamp
- **FR-UC7.1.9**: System shall update seller's sales history
- **FR-UC7.1.10**: System shall allow dispute resolution process (if implemented)

**Input**: Purchase confirmation, receipt confirmation
**Output**: Transaction completed, listing marked as sold
**Pre-condition**: Buyer logged in, listing available
**Post-condition**: Purchase confirmed, transaction completed

---

### 2.5 Admin Functions

#### FR-UC8.1: Trust Badge Management
**Use Case**: UC8 - Update Trust Badge

**Requirements**:
- **FR-UC8.1.1**: System shall allow admin to assign trust badges to users
- **FR-UC8.1.2**: System shall track badge types: Verified Seller, Top Rated, Trusted Buyer, etc.
- **FR-UC8.1.3**: System shall display badges on user profiles and listings
- **FR-UC8.1.4**: System shall allow admin to revoke badges
- **FR-UC8.1.5**: System shall maintain badge assignment history
- **FR-UC8.1.6**: System shall automatically award badges based on criteria (optional):
  - Verified Seller: 5+ successful sales
  - Top Rated: 4.5+ average rating
- **FR-UC8.1.7**: System shall show badge criteria and requirements to users

**Input**: User ID, badge type, action (assign/revoke)
**Output**: Badge assigned or revoked, profile updated
**Pre-condition**: User history and reputation data available
**Post-condition**: Trust badge assigned or revoked

---

#### FR-UC9.1: User Management
**Use Case**: UC9 - Manage User

**Requirements**:
- **FR-UC9.1.1**: System shall allow admin to view all users with filtering and search
- **FR-UC9.1.2**: System shall allow admin to suspend user accounts
- **FR-UC9.1.3**: System shall allow admin to delete user accounts (with data retention policy)
- **FR-UC9.1.4**: System shall allow admin to update user roles (Seller/Buyer)
- **FR-UC9.1.5**: System shall maintain audit log of all admin actions on users
- **FR-UC9.1.6**: System shall send notification email to user when account status changes
- **FR-UC9.1.7**: System shall prevent admin from deleting their own account
- **FR-UC9.1.8**: System shall display user statistics: listings count, sales count, registration date

**Input**: User ID, action (suspend/delete/update)
**Output**: User account updated, audit log entry created
**Pre-condition**: Admin logged in with appropriate privileges
**Post-condition**: User account updated/suspended/deleted

---

#### FR-UC10.1: Listing Management
**Use Case**: UC10 - Manage Phone Listing

**Requirements**:
- **FR-UC10.1.1**: System shall allow admin to view all listings with status filter
- **FR-UC10.1.2**: System shall allow admin to approve pending listings
- **FR-UC10.1.3**: System shall allow admin to reject listings with mandatory reason
- **FR-UC10.1.4**: System shall allow admin to edit listing details before approval
- **FR-UC10.1.5**: System shall allow admin to remove/delete inappropriate listings
- **FR-UC10.1.6**: System shall send notification to seller when listing is approved/rejected
- **FR-UC10.1.7**: System shall maintain audit log of all listing management actions
- **FR-UC10.1.8**: System shall display listing statistics: views, inquiries, status history
- **FR-UC10.1.9**: System shall allow bulk actions (approve/reject multiple listings)

**Input**: Listing ID, action (approve/reject/edit/delete), reason (if rejected)
**Output**: Listing status updated, seller notified
**Pre-condition**: Seller submitted listing for approval
**Post-condition**: Listing approved and published or rejected with feedback

---

## 3. Non-Functional Requirements

### 3.1 Performance Requirements
- **NFR-PERF-1**: System shall respond to price prediction requests within 2 seconds
- **NFR-PERF-2**: System shall load listing browse page within 3 seconds
- **NFR-PERF-3**: System shall support at least 100 concurrent users
- **NFR-PERF-4**: System shall handle at least 1000 listings without performance degradation
- **NFR-PERF-5**: Image uploads shall complete within 10 seconds for files up to 5MB

### 3.2 Security Requirements
- **NFR-SEC-1**: System shall encrypt passwords using bcrypt or similar secure hashing
- **NFR-SEC-2**: System shall use HTTPS for all communications
- **NFR-SEC-3**: System shall implement CSRF protection for all forms
- **NFR-SEC-4**: System shall sanitize all user inputs to prevent SQL injection and XSS
- **NFR-SEC-5**: System shall implement role-based access control (RBAC)
- **NFR-SEC-6**: System shall log all authentication attempts and admin actions
- **NFR-SEC-7**: System shall implement session timeout (30 minutes of inactivity)
- **NFR-SEC-8**: System shall validate file uploads (type, size) for images

### 3.3 Usability Requirements
- **NFR-USE-1**: System shall be responsive and work on desktop, tablet, and mobile devices
- **NFR-USE-2**: System shall provide clear error messages for user actions
- **NFR-USE-3**: System shall support keyboard navigation
- **NFR-USE-4**: System shall provide loading indicators for long operations
- **NFR-USE-5**: System shall maintain consistent UI/UX across all pages

### 3.4 Reliability Requirements
- **NFR-REL-1**: System shall have 99% uptime availability
- **NFR-REL-2**: System shall implement database backups daily
- **NFR-REL-3**: System shall handle errors gracefully without exposing system details
- **NFR-REL-4**: System shall implement transaction rollback on failures

### 3.5 Scalability Requirements
- **NFR-SCAL-1**: System architecture shall support horizontal scaling
- **NFR-SCAL-2**: Database design shall support growth to 100,000+ users
- **NFR-SCAL-3**: Image storage shall use scalable solution (cloud storage or CDN)

### 3.6 Compatibility Requirements
- **NFR-COMP-1**: System shall support modern browsers (Chrome, Firefox, Safari, Edge - last 2 versions)
- **NFR-COMP-2**: System shall support Python 3.7+
- **NFR-COMP-3**: System shall work with PostgreSQL or MySQL database

---

## 4. Database Requirements

### 4.1 Data Models

#### Users Table
- `user_id` (Primary Key, Auto-increment)
- `email` (Unique, Not Null)
- `password_hash` (Not Null)
- `full_name` (Not Null)
- `phone_number` (Not Null)
- `user_type` (Enum: Seller, Buyer, Admin)
- `email_verified` (Boolean, Default False)
- `account_status` (Enum: Active, Suspended, Deleted)
- `created_at` (Timestamp)
- `updated_at` (Timestamp)
- `last_login` (Timestamp, Nullable)

#### Listings Table
- `listing_id` (Primary Key, Auto-increment)
- `seller_id` (Foreign Key -> Users)
- `brand` (Not Null)
- `model` (Not Null)
- `ram_capacity` (Integer, Not Null)
- `internal_memory` (Integer, Not Null)
- `used_time_months` (Integer, Not Null)
- `battery_health` (Integer, Not Null)
- `condition_description` (Text)
- `asking_price` (Decimal, Not Null)
- `predicted_price` (Decimal, Not Null)
- `status` (Enum: Pending, Approved, Rejected, Sold, Expired)
- `rejection_reason` (Text, Nullable)
- `created_at` (Timestamp)
- `updated_at` (Timestamp)
- `approved_at` (Timestamp, Nullable)
- `sold_at` (Timestamp, Nullable)

#### Listing Images Table
- `image_id` (Primary Key, Auto-increment)
- `listing_id` (Foreign Key -> Listings)
- `image_path` (String, Not Null)
- `is_primary` (Boolean, Default False)
- `uploaded_at` (Timestamp)

#### Transactions Table
- `transaction_id` (Primary Key, Auto-increment)
- `listing_id` (Foreign Key -> Listings)
- `buyer_id` (Foreign Key -> Users)
- `seller_id` (Foreign Key -> Users)
- `purchase_price` (Decimal, Not Null)
- `status` (Enum: Requested, Accepted, Rejected, Completed, Cancelled)
- `requested_at` (Timestamp)
- `accepted_at` (Timestamp, Nullable)
- `completed_at` (Timestamp, Nullable)

#### Trust Badges Table
- `badge_id` (Primary Key, Auto-increment)
- `user_id` (Foreign Key -> Users)
- `badge_type` (String, Not Null)
- `assigned_by` (Foreign Key -> Users, Admin)
- `assigned_at` (Timestamp)
- `revoked_at` (Timestamp, Nullable)

#### Audit Logs Table
- `log_id` (Primary Key, Auto-increment)
- `user_id` (Foreign Key -> Users, Nullable)
- `action_type` (String, Not Null)
- `entity_type` (String, Not Null)
- `entity_id` (Integer, Not Null)
- `details` (JSON, Nullable)
- `ip_address` (String)
- `created_at` (Timestamp)

### 4.2 Database Constraints
- Email must be unique across all users
- Listing status transitions must follow valid state machine
- Foreign key constraints must be enforced
- Soft delete for users (mark as deleted, retain data)

---

## 5. API Requirements

### 5.1 Authentication Endpoints
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `POST /api/auth/verify-email` - Email verification
- `POST /api/auth/reset-password` - Password reset request
- `POST /api/auth/reset-password-confirm` - Password reset confirmation

### 5.2 Listing Endpoints
- `GET /api/listings` - Browse listings (with filters)
- `GET /api/listings/{id}` - Get listing details
- `POST /api/listings` - Create new listing
- `PUT /api/listings/{id}` - Update listing
- `DELETE /api/listings/{id}` - Delete listing
- `GET /api/listings/my-listings` - Get seller's listings
- `POST /api/listings/{id}/predict-price` - Get price prediction

### 5.3 Transaction Endpoints
- `POST /api/transactions` - Create purchase request
- `PUT /api/transactions/{id}/accept` - Accept purchase request
- `PUT /api/transactions/{id}/confirm` - Confirm purchase completion
- `GET /api/transactions/my-transactions` - Get user's transactions

### 5.4 Admin Endpoints
- `GET /api/admin/users` - List all users
- `PUT /api/admin/users/{id}` - Update user
- `DELETE /api/admin/users/{id}` - Delete user
- `GET /api/admin/listings` - List all listings
- `PUT /api/admin/listings/{id}/approve` - Approve listing
- `PUT /api/admin/listings/{id}/reject` - Reject listing
- `POST /api/admin/badges` - Assign trust badge
- `DELETE /api/admin/badges/{id}` - Revoke trust badge

---

## 6. UI/UX Requirements

### 6.1 Page Requirements
- **Home Page**: Public landing page with featured listings
- **Login/Register Pages**: Authentication forms
- **Seller Dashboard**: Listings management, create listing form
- **Buyer Dashboard**: Browse listings, search, filters
- **Listing Detail Page**: Full listing information, contact seller
- **Admin Dashboard**: User management, listing approval, analytics
- **User Profile Page**: User information, badges, history

### 6.2 Component Requirements
- Responsive navigation bar with user menu
- Search bar with autocomplete
- Filter sidebar for listings
- Image gallery with lightbox
- Price prediction display component
- Status badges and indicators
- Pagination controls
- Toast notifications for actions

---

## 7. Integration Requirements

### 7.1 Email Service
- **REQ-INT-1**: System shall integrate with email service (SendGrid, Mailgun, or SMTP)
- **REQ-INT-2**: System shall send verification emails
- **REQ-INT-3**: System shall send notification emails for status changes
- **REQ-INT-4**: System shall send password reset emails

### 7.2 File Storage
- **REQ-INT-5**: System shall integrate with cloud storage (AWS S3, Google Cloud Storage) for images
- **REQ-INT-6**: System shall resize images automatically
- **REQ-INT-7**: System shall generate thumbnails for listings

---

## 8. Testing Requirements

### 8.1 Unit Testing
- All utility functions shall have unit tests
- Price prediction logic shall be tested
- Input validation functions shall be tested

### 8.2 Integration Testing
- Authentication flow shall be tested
- Listing creation and approval flow shall be tested
- Purchase flow shall be tested

### 8.3 User Acceptance Testing
- All use cases shall be tested end-to-end
- UI/UX shall be tested with real users

---

## 9. Deployment Requirements

### 9.1 Environment Setup
- **REQ-DEP-1**: System shall support development, staging, and production environments
- **REQ-DEP-2**: Environment variables shall be used for configuration
- **REQ-DEP-3**: Database migrations shall be automated

### 9.2 Monitoring
- **REQ-DEP-4**: System shall implement application logging
- **REQ-DEP-5**: System shall monitor error rates and performance metrics
- **REQ-DEP-6**: System shall send alerts for critical errors

---

## 10. Future Enhancements (Out of Scope)

- Payment gateway integration
- In-app messaging between buyers and sellers
- Rating and review system
- Advanced analytics dashboard
- Mobile app (iOS/Android)
- Real-time notifications (WebSocket)
- Advanced search with ML recommendations
- Price tracking and alerts

---

## 11. Assumptions and Constraints

### Assumptions
- Users have valid email addresses
- Users have internet connectivity
- Payment transactions occur outside the platform
- Delivery/shipping is handled by users

### Constraints
- Must use existing ML model for price prediction
- Must support NPR currency
- Must comply with data protection regulations
- Budget constraints may limit third-party service integrations

---

## 12. Glossary

- **Listing**: A phone advertisement created by a seller
- **Trust Badge**: Visual indicator of user reliability/verification
- **Predicted Price**: AI-generated price estimate based on phone specifications
- **Asking Price**: Price set by seller for their listing
- **NPR**: Nepalese Rupees (currency)

---

## Document Approval

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Project Manager | | | |
| Technical Lead | | | |
| Product Owner | | | |

---

**End of Requirements Document**

