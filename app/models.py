"""
Database models for SmartResell platform.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from enum import Enum

db = SQLAlchemy()


class UserType(Enum):
    SELLER = "Seller"
    BUYER = "Buyer"
    ADMIN = "Admin"


class AccountStatus(Enum):
    ACTIVE = "Active"
    SUSPENDED = "Suspended"
    DELETED = "Deleted"


class ListingStatus(Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    SOLD = "Sold"
    EXPIRED = "Expired"


class TransactionStatus(Enum):
    REQUESTED = "Requested"
    ACCEPTED = "Accepted"
    REJECTED = "Rejected"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class User(UserMixin, db.Model):
    """User model for sellers, buyers, and admins."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    user_type = db.Column(db.Enum(UserType), nullable=False, default=UserType.BUYER)
    email_verified = db.Column(db.Boolean, default=False, nullable=False)
    account_status = db.Column(db.Enum(AccountStatus), default=AccountStatus.ACTIVE, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    listings = db.relationship('Listing', backref='seller', lazy=True, foreign_keys='Listing.seller_id')
    purchase_requests = db.relationship('Transaction', backref='buyer', lazy=True, foreign_keys='Transaction.buyer_id')
    sales = db.relationship('Transaction', backref='seller', lazy=True, foreign_keys='Transaction.seller_id')
    badges = db.relationship('TrustBadge', backref='user', lazy=True, foreign_keys='TrustBadge.user_id')
    audit_logs = db.relationship('AuditLog', backref='user', lazy=True)
    
    def set_password(self, password):
        """Hash and set password."""
        # Use pbkdf2:sha256 method for compatibility with Python 3.9
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """Check password against hash."""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """Check if user is admin."""
        return self.user_type == UserType.ADMIN
    
    def is_seller(self):
        """Check if user is seller."""
        return self.user_type == UserType.SELLER
    
    def is_buyer(self):
        """Check if user is buyer."""
        return self.user_type == UserType.BUYER
    
    def __repr__(self):
        return f'<User {self.email}>'


class Listing(db.Model):
    """Phone listing model."""
    __tablename__ = 'listings'
    
    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    brand = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    ram_capacity = db.Column(db.Integer, nullable=False)
    internal_memory = db.Column(db.Integer, nullable=False)
    used_time_months = db.Column(db.Integer, nullable=False)
    battery_health = db.Column(db.Integer, nullable=False)
    condition_description = db.Column(db.Text, nullable=False)
    asking_price = db.Column(db.Numeric(10, 2), nullable=False)
    predicted_price = db.Column(db.Numeric(10, 2), nullable=False)
    contact_number = db.Column(db.String(20), nullable=True)  # Optional contact number for this listing
    show_contact = db.Column(db.Boolean, default=True, nullable=False)  # Whether to show contact number
    status = db.Column(db.Enum(ListingStatus), default=ListingStatus.PENDING, nullable=False)
    rejection_reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    approved_at = db.Column(db.DateTime, nullable=True)
    sold_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    images = db.relationship('ListingImage', backref='listing', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='listing', lazy=True)
    
    def __repr__(self):
        return f'<Listing {self.brand} {self.model} - {self.status.value}>'


class ListingImage(db.Model):
    """Listing images model."""
    __tablename__ = 'listing_images'
    
    id = db.Column(db.Integer, primary_key=True)
    listing_id = db.Column(db.Integer, db.ForeignKey('listings.id'), nullable=False)
    image_path = db.Column(db.String(255), nullable=False)
    is_primary = db.Column(db.Boolean, default=False, nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<ListingImage {self.image_path}>'


class Transaction(db.Model):
    """Purchase transaction model."""
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    listing_id = db.Column(db.Integer, db.ForeignKey('listings.id'), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    purchase_price = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.Enum(TransactionStatus), default=TransactionStatus.REQUESTED, nullable=False)
    requested_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    accepted_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<Transaction {self.id} - {self.status.value}>'


class TrustBadge(db.Model):
    """Trust badge model."""
    __tablename__ = 'trust_badges'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    badge_type = db.Column(db.String(50), nullable=False)  # Verified Seller, Top Rated, Trusted Buyer
    assigned_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    revoked_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    assigned_by_user = db.relationship('User', foreign_keys=[assigned_by], backref='badges_assigned')
    
    def is_active(self):
        """Check if badge is active."""
        return self.revoked_at is None
    
    def __repr__(self):
        return f'<TrustBadge {self.badge_type} - User {self.user_id}>'


class AuditLog(db.Model):
    """Audit log for admin actions."""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action_type = db.Column(db.String(50), nullable=False)  # approve_listing, reject_listing, suspend_user, etc.
    entity_type = db.Column(db.String(50), nullable=False)  # listing, user, transaction
    entity_id = db.Column(db.Integer, nullable=False)
    details = db.Column(db.Text, nullable=True)  # JSON string for additional details
    ip_address = db.Column(db.String(45), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<AuditLog {self.action_type} - {self.entity_type} {self.entity_id}>'

