"""
Admin routes for SmartResell platform.
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.models import (
    db, User, Listing, ListingStatus, Transaction, TransactionStatus,
    TrustBadge, AuditLog, AccountStatus, UserType
)
from datetime import datetime

bp = Blueprint('admin', __name__)


def admin_required(f):
    """Decorator to require admin access."""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.home'))
        return f(*args, **kwargs)
    return decorated_function


def log_admin_action(action_type, entity_type, entity_id, details=None):
    """Log admin action to audit log."""
    log = AuditLog(
        user_id=current_user.id,
        action_type=action_type,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()


@bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard."""
    stats = {
        'total_users': User.query.count(),
        'total_listings': Listing.query.count(),
        'pending_listings': Listing.query.filter_by(status=ListingStatus.PENDING).count(),
        'approved_listings': Listing.query.filter_by(status=ListingStatus.APPROVED).count(),
        'sold_listings': Listing.query.filter_by(status=ListingStatus.SOLD).count(),
        'total_transactions': Transaction.query.count(),
        'pending_transactions': Transaction.query.filter_by(status=TransactionStatus.REQUESTED).count(),
    }
    
    recent_listings = Listing.query.order_by(Listing.created_at.desc()).limit(10).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html', stats=stats, 
                         recent_listings=recent_listings, recent_users=recent_users)


@bp.route('/users')
@login_required
@admin_required
def users():
    """Manage users."""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    user_type = request.args.get('user_type', '')
    status = request.args.get('status', '')
    
    query = User.query
    
    if search:
        query = query.filter(
            db.or_(
                User.email.ilike(f'%{search}%'),
                User.full_name.ilike(f'%{search}%')
            )
        )
    
    if user_type:
        query = query.filter_by(user_type=UserType(user_type))
    
    if status:
        query = query.filter_by(account_status=AccountStatus(status))
    
    users = query.order_by(User.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('admin/users.html', users=users, search=search, 
                         user_type=user_type, status=status)


@bp.route('/users/<int:user_id>/suspend', methods=['POST'])
@login_required
@admin_required
def suspend_user(user_id):
    """Suspend user account."""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot suspend your own account.', 'warning')
        return redirect(url_for('admin.users'))
    
    user.account_status = AccountStatus.SUSPENDED
    db.session.commit()
    
    log_admin_action('suspend_user', 'user', user_id, f'Suspended user {user.email}')
    flash(f'User {user.email} has been suspended.', 'success')
    return redirect(url_for('admin.users'))


@bp.route('/users/<int:user_id>/activate', methods=['POST'])
@login_required
@admin_required
def activate_user(user_id):
    """Activate user account."""
    user = User.query.get_or_404(user_id)
    user.account_status = AccountStatus.ACTIVE
    db.session.commit()
    
    log_admin_action('activate_user', 'user', user_id, f'Activated user {user.email}')
    flash(f'User {user.email} has been activated.', 'success')
    return redirect(url_for('admin.users'))


@bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Delete user account (soft delete)."""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot delete your own account.', 'warning')
        return redirect(url_for('admin.users'))
    
    user.account_status = AccountStatus.DELETED
    db.session.commit()
    
    log_admin_action('delete_user', 'user', user_id, f'Deleted user {user.email}')
    flash(f'User {user.email} has been deleted.', 'success')
    return redirect(url_for('admin.users'))


@bp.route('/listings')
@login_required
@admin_required
def listings():
    """Manage listings."""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = Listing.query
    
    if status_filter:
        query = query.filter_by(status=ListingStatus(status_filter))
    
    listings = query.order_by(Listing.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('admin/listings.html', listings=listings, status_filter=status_filter)


@bp.route('/listings/<int:listing_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_listing(listing_id):
    """Approve listing."""
    listing = Listing.query.get_or_404(listing_id)
    
    listing.status = ListingStatus.APPROVED
    listing.approved_at = datetime.utcnow()
    listing.rejection_reason = None
    db.session.commit()
    
    log_admin_action('approve_listing', 'listing', listing_id, f'Approved listing {listing.brand} {listing.model}')
    flash('Listing approved successfully.', 'success')
    return redirect(url_for('admin.listings'))


@bp.route('/listings/<int:listing_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_listing(listing_id):
    """Reject listing."""
    listing = Listing.query.get_or_404(listing_id)
    reason = request.form.get('reason', 'No reason provided')
    
    listing.status = ListingStatus.REJECTED
    listing.rejection_reason = reason
    db.session.commit()
    
    log_admin_action('reject_listing', 'listing', listing_id, f'Rejected listing: {reason}')
    flash('Listing rejected successfully.', 'success')
    return redirect(url_for('admin.listings'))


@bp.route('/listings/<int:listing_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_listing(listing_id):
    """Delete listing."""
    listing = Listing.query.get_or_404(listing_id)
    
    # Delete images
    from flask import current_app
    import os
    for image in listing.images:
        image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], image.image_path)
        if os.path.exists(image_path):
            os.remove(image_path)
    
    db.session.delete(listing)
    db.session.commit()
    
    log_admin_action('delete_listing', 'listing', listing_id, 'Deleted listing')
    flash('Listing deleted successfully.', 'success')
    return redirect(url_for('admin.listings'))


@bp.route('/badges')
@login_required
@admin_required
def badges():
    """Manage trust badges."""
    users = User.query.filter_by(account_status=AccountStatus.ACTIVE).all()
    badges = TrustBadge.query.filter_by(revoked_at=None).all()
    
    return render_template('admin/badges.html', users=users, badges=badges)


@bp.route('/badges/assign', methods=['POST'])
@login_required
@admin_required
def assign_badge():
    """Assign trust badge to user."""
    user_id = request.form.get('user_id', type=int)
    badge_type = request.form.get('badge_type')
    
    if not user_id or not badge_type:
        flash('Invalid request.', 'danger')
        return redirect(url_for('admin.badges'))
    
    user = User.query.get_or_404(user_id)
    
    # Check if user already has this active badge
    existing = TrustBadge.query.filter_by(
        user_id=user_id,
        badge_type=badge_type,
        revoked_at=None
    ).first()
    
    if existing:
        flash('User already has this badge.', 'info')
        return redirect(url_for('admin.badges'))
    
    badge = TrustBadge(
        user_id=user_id,
        badge_type=badge_type,
        assigned_by=current_user.id
    )
    
    db.session.add(badge)
    db.session.commit()
    
    log_admin_action('assign_badge', 'badge', badge.id, f'Assigned {badge_type} to {user.email}')
    flash(f'Badge assigned to {user.full_name}.', 'success')
    return redirect(url_for('admin.badges'))


@bp.route('/badges/<int:badge_id>/revoke', methods=['POST'])
@login_required
@admin_required
def revoke_badge(badge_id):
    """Revoke trust badge."""
    badge = TrustBadge.query.get_or_404(badge_id)
    badge.revoked_at = datetime.utcnow()
    db.session.commit()
    
    log_admin_action('revoke_badge', 'badge', badge_id, f'Revoked badge {badge.badge_type}')
    flash('Badge revoked successfully.', 'success')
    return redirect(url_for('admin.badges'))


@bp.route('/transactions')
@login_required
@admin_required
def transactions():
    """View all transactions."""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = Transaction.query
    
    if status_filter:
        query = query.filter_by(status=TransactionStatus(status_filter))
    
    transactions = query.order_by(Transaction.requested_at.desc()).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('admin/transactions.html', transactions=transactions, status_filter=status_filter)


@bp.route('/audit-logs')
@login_required
@admin_required
def audit_logs():
    """View audit logs."""
    page = request.args.get('page', 1, type=int)
    logs = AuditLog.query.order_by(AuditLog.created_at.desc()).paginate(page=page, per_page=50, error_out=False)
    
    return render_template('admin/audit_logs.html', logs=logs)

