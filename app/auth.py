"""
Authentication routes for SmartResell platform.
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db, User, UserType, AccountStatus
from app.forms import RegistrationForm, LoginForm, PasswordResetRequestForm, PasswordResetForm
from datetime import datetime

bp = Blueprint('auth', __name__)


@bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration."""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # Check if email already exists
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered. Please login instead.', 'danger')
            return render_template('auth/register.html', form=form)
        
        # Create new user
        user = User(
            email=form.email.data,
            full_name=form.full_name.data,
            phone_number=form.phone_number.data,
            user_type=UserType(form.user_type.data)
        )
        user.set_password(form.password.data)
        user.email_verified = False  # In production, send verification email
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', form=form)


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login."""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.check_password(form.password.data):
            # Check account status
            if user.account_status == AccountStatus.SUSPENDED:
                flash('Your account has been suspended. Please contact support.', 'danger')
                return render_template('auth/login.html', form=form)
            
            if user.account_status == AccountStatus.DELETED:
                flash('Account not found.', 'danger')
                return render_template('auth/login.html', form=form)
            
            # Check email verification (optional - can be enforced)
            # if not user.email_verified:
            #     flash('Please verify your email before logging in.', 'warning')
            #     return render_template('auth/login.html', form=form)
            
            # Login user
            login_user(user, remember=(form.remember_me.data == '1'))
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            # Redirect based on user type
            flash(f'Welcome back, {user.full_name}!', 'success')
            if user.is_admin():
                return redirect(url_for('admin.dashboard'))
            elif user.is_seller():
                return redirect(url_for('listings.my_listings'))
            else:
                return redirect(url_for('listings.browse'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('auth/login.html', form=form)


@bp.route('/logout')
@login_required
def logout():
    """User logout."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.home'))


@bp.route('/reset-password-request', methods=['GET', 'POST'])
def reset_password_request():
    """Request password reset."""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = PasswordResetRequestForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            # In production, send password reset email
            flash('If an account exists with that email, a password reset link has been sent.', 'info')
        else:
            # Don't reveal if email exists for security
            flash('If an account exists with that email, a password reset link has been sent.', 'info')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/reset_password_request.html', form=form)


@bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Reset password with token."""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    # In production, verify token from email
    # For now, this is a placeholder
    form = PasswordResetForm()
    if form.validate_on_submit():
        # In production, get user from token
        flash('Password reset functionality requires email integration.', 'info')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/reset_password.html', form=form)

