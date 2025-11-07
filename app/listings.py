"""
Listing routes for SmartResell platform.
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.models import db, Listing, ListingImage, ListingStatus, Transaction, TransactionStatus, User
from app.forms import ListingForm, SearchFilterForm
from app.utils import load_model_data, initialize_brand_data, predict_price
from datetime import datetime, timedelta
import os
import json
from PIL import Image

bp = Blueprint('listings', __name__)

# Load model data once
_model_data = None
_brand_models = None
_brand_defaults = None

def get_model_data():
    """Lazy load model data."""
    global _model_data, _brand_models, _brand_defaults
    if _model_data is None:
        _model_data = load_model_data()
        _brand_models, _brand_defaults = initialize_brand_data(_model_data['processed_data'])
    return _model_data, _brand_models, _brand_defaults


def allowed_file(filename):
    """Check if file extension is allowed."""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_listing_image(file, listing_id):
    """Save uploaded image and return path."""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Create unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        filename = f"{listing_id}_{timestamp}_{filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], 'listings', filename)
        file.save(filepath)
        
        # Resize image if needed (optional)
        try:
            img = Image.open(filepath)
            img.thumbnail((800, 800))
            img.save(filepath)
        except Exception:
            pass
        
        return f"listings/{filename}"
    return None


@bp.route('/browse', methods=['GET', 'POST'])
def browse():
    """Browse all active listings."""
    model_data, brand_models, brand_defaults = get_model_data()
    form = SearchFilterForm()
    
    # Populate brand choices
    brands = sorted(brand_models.keys())
    form.brand.choices = [('', 'All Brands')] + [(b, b) for b in brands]
    
    # Get all active listings (exclude SOLD and EXPIRED)
    query = Listing.query.filter(
        Listing.status.in_([ListingStatus.APPROVED, ListingStatus.PENDING])
    )
    
    # Apply filters
    if request.method == 'POST' or request.args.get('search'):
        search = request.form.get('search') or request.args.get('search', '')
        if search:
            query = query.filter(
                db.or_(
                    Listing.brand.ilike(f'%{search}%'),
                    Listing.model.ilike(f'%{search}%')
                )
            )
        
        brand = request.form.get('brand') or request.args.get('brand', '')
        if brand:
            query = query.filter_by(brand=brand)
        
        min_price = request.form.get('min_price') or request.args.get('min_price')
        if min_price:
            try:
                query = query.filter(Listing.asking_price >= float(min_price))
            except ValueError:
                pass
        
        max_price = request.form.get('max_price') or request.args.get('max_price')
        if max_price:
            try:
                query = query.filter(Listing.asking_price <= float(max_price))
            except ValueError:
                pass
        
        min_ram = request.form.get('min_ram') or request.args.get('min_ram')
        if min_ram:
            try:
                query = query.filter(Listing.ram_capacity >= int(min_ram))
            except ValueError:
                pass
        
        min_storage = request.form.get('min_storage') or request.args.get('min_storage')
        if min_storage:
            try:
                query = query.filter(Listing.internal_memory >= int(min_storage))
            except ValueError:
                pass
    
    # Apply sorting
    sort_by = request.form.get('sort_by') or request.args.get('sort_by', 'date_desc')
    if sort_by == 'price_asc':
        query = query.order_by(Listing.asking_price.asc())
    elif sort_by == 'price_desc':
        query = query.order_by(Listing.asking_price.desc())
    elif sort_by == 'date_asc':
        query = query.order_by(Listing.created_at.asc())
    else:  # date_desc
        query = query.order_by(Listing.created_at.desc())
    
    # Pagination
    page = request.args.get('page', 1, type=int)
    listings = query.paginate(page=page, per_page=20, error_out=False)
    
    return render_template('listings/browse.html', listings=listings, form=form, 
                         brands=brands, brand_models_json=json.dumps(brand_models))


@bp.route('/<int:listing_id>')
def view(listing_id):
    """View listing details."""
    listing = Listing.query.get_or_404(listing_id)
    
    # Show all active listings (exclude SOLD and EXPIRED for non-owners)
    if listing.status in [ListingStatus.SOLD, ListingStatus.EXPIRED]:
        if not current_user.is_authenticated or (listing.seller_id != current_user.id and not current_user.is_admin()):
            flash('This listing is no longer available.', 'warning')
            return redirect(url_for('listings.browse'))
    
    return render_template('listings/view.html', listing=listing)


@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create new listing."""
    if not current_user.is_seller() and not current_user.is_admin():
        flash('Only sellers can create listings.', 'danger')
        return redirect(url_for('main.home'))
    
    model_data, brand_models, brand_defaults = get_model_data()
    form = ListingForm()
    
    # Populate brand choices dynamically via JavaScript
    brands = sorted(brand_models.keys())
    
    if form.validate_on_submit():
        # Get price prediction
        predicted_price, err = predict_price(
            form.brand.data,
            form.model.data,
            form.ram_capacity.data,
            form.internal_memory.data,
            form.used_time_months.data,
            form.battery_health.data,
            model_data,
            brand_defaults,
            brand_models
        )
        
        if err:
            flash(f'Error predicting price: {err}', 'danger')
            return render_template('listings/create.html', form=form, brands=brands, 
                                 brand_models_json=json.dumps(brand_models))
        
        # Create listing - automatically approved
        # Use provided contact number or default to seller's account phone number
        contact_number = form.contact_number.data.strip() if form.contact_number.data and form.contact_number.data.strip() else current_user.phone_number
        show_contact = form.show_contact.data == 'True' if form.show_contact.data else True
        
        listing = Listing(
            seller_id=current_user.id,
            brand=form.brand.data,
            model=form.model.data,
            ram_capacity=form.ram_capacity.data,
            internal_memory=form.internal_memory.data,
            used_time_months=form.used_time_months.data,
            battery_health=form.battery_health.data,
            condition_description=form.condition_description.data,
            asking_price=float(form.asking_price.data),
            predicted_price=float(predicted_price),
            contact_number=contact_number,
            show_contact=show_contact,
            status=ListingStatus.APPROVED,
            approved_at=datetime.utcnow()
        )
        
        db.session.add(listing)
        db.session.flush()  # Get listing ID
        
        # Handle image uploads
        if 'images' in request.files:
            files = request.files.getlist('images')
            primary_set = False
            for file in files:
                if file.filename:
                    image_path = save_listing_image(file, listing.id)
                    if image_path:
                        image = ListingImage(
                            listing_id=listing.id,
                            image_path=image_path,
                            is_primary=not primary_set
                        )
                        primary_set = True
                        db.session.add(image)
        
        db.session.commit()
        flash('Listing created successfully and is now live!', 'success')
        return redirect(url_for('listings.my_listings'))
    
    return render_template('listings/create.html', form=form, brands=brands, 
                         brand_models_json=json.dumps(brand_models))


@bp.route('/my-listings')
@login_required
def my_listings():
    """View seller's listings."""
    if not current_user.is_seller() and not current_user.is_admin():
        flash('Only sellers can view listings.', 'danger')
        return redirect(url_for('main.home'))
    
    listings = Listing.query.filter_by(seller_id=current_user.id)\
        .order_by(Listing.created_at.desc()).all()
    
    return render_template('listings/my_listings.html', listings=listings)


@bp.route('/<int:listing_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(listing_id):
    """Edit listing."""
    listing = Listing.query.get_or_404(listing_id)
    
    # Check permissions
    if listing.seller_id != current_user.id and not current_user.is_admin():
        flash('You do not have permission to edit this listing.', 'danger')
        return redirect(url_for('listings.view', listing_id=listing_id))
    
    # Can only edit active listings (not sold or expired)
    if listing.status in [ListingStatus.SOLD, ListingStatus.EXPIRED]:
        flash('Cannot edit sold or expired listings.', 'warning')
        return redirect(url_for('listings.view', listing_id=listing_id))
    
    model_data, brand_models, brand_defaults = get_model_data()
    form = ListingForm(obj=listing)
    brands = sorted(brand_models.keys())
    
    # Pre-populate form with existing contact info
    if listing.contact_number and listing.contact_number != listing.seller.phone_number:
        form.contact_number.data = listing.contact_number
    form.show_contact.data = 'True' if listing.show_contact else 'False'
    
    if form.validate_on_submit():
        # Update listing
        listing.brand = form.brand.data
        listing.model = form.model.data
        listing.ram_capacity = form.ram_capacity.data
        listing.internal_memory = form.internal_memory.data
        listing.used_time_months = form.used_time_months.data
        listing.battery_health = form.battery_health.data
        listing.condition_description = form.condition_description.data
        listing.asking_price = float(form.asking_price.data)
        
        # Update contact information
        contact_number = form.contact_number.data.strip() if form.contact_number.data and form.contact_number.data.strip() else current_user.phone_number
        listing.contact_number = contact_number
        listing.show_contact = form.show_contact.data == 'True' if form.show_contact.data else listing.show_contact
        
        # Recalculate predicted price
        predicted_price, err = predict_price(
            listing.brand, listing.model, listing.ram_capacity,
            listing.internal_memory, listing.used_time_months,
            listing.battery_health, model_data, brand_defaults, brand_models
        )
        if not err:
            listing.predicted_price = float(predicted_price)
        
        # Keep status as APPROVED (or current status if already approved)
        if listing.status == ListingStatus.PENDING:
            listing.status = ListingStatus.APPROVED
            listing.approved_at = datetime.utcnow()
        listing.rejection_reason = None
        
        db.session.commit()
        flash('Listing updated successfully!', 'success')
        return redirect(url_for('listings.my_listings'))
    
    return render_template('listings/edit.html', form=form, listing=listing, 
                         brands=brands, brand_models_json=json.dumps(brand_models))


@bp.route('/<int:listing_id>/mark-sold', methods=['POST'])
@login_required
def mark_sold(listing_id):
    """Mark listing as sold (seller only)."""
    listing = Listing.query.get_or_404(listing_id)
    
    # Check permissions - only seller can mark as sold
    if listing.seller_id != current_user.id and not current_user.is_admin():
        flash('You do not have permission to change this listing status.', 'danger')
        return redirect(url_for('listings.view', listing_id=listing_id))
    
    # Can only mark active listings as sold
    if listing.status not in [ListingStatus.APPROVED, ListingStatus.PENDING]:
        flash('Can only mark active listings as sold.', 'warning')
        return redirect(url_for('listings.view', listing_id=listing_id))
    
    listing.status = ListingStatus.SOLD
    listing.sold_at = datetime.utcnow()
    db.session.commit()
    
    flash('Listing marked as sold successfully.', 'success')
    return redirect(url_for('listings.my_listings'))


@bp.route('/<int:listing_id>/delete', methods=['POST'])
@login_required
def delete(listing_id):
    """Delete listing."""
    listing = Listing.query.get_or_404(listing_id)
    
    # Check permissions
    if listing.seller_id != current_user.id and not current_user.is_admin():
        flash('You do not have permission to delete this listing.', 'danger')
        return redirect(url_for('listings.view', listing_id=listing_id))
    
    # Delete images from filesystem
    for image in listing.images:
        image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], image.image_path)
        if os.path.exists(image_path):
            os.remove(image_path)
    
    db.session.delete(listing)
    db.session.commit()
    
    flash('Listing deleted successfully.', 'success')
    return redirect(url_for('listings.my_listings'))


@bp.route('/<int:listing_id>/purchase', methods=['POST'])
@login_required
def purchase(listing_id):
    """Create purchase request."""
    listing = Listing.query.get_or_404(listing_id)
    
    # Allow purchase of active listings (APPROVED or PENDING)
    if listing.status not in [ListingStatus.APPROVED, ListingStatus.PENDING]:
        flash('This listing is not available for purchase.', 'danger')
        return redirect(url_for('listings.view', listing_id=listing_id))
    
    if listing.seller_id == current_user.id:
        flash('You cannot purchase your own listing.', 'warning')
        return redirect(url_for('listings.view', listing_id=listing_id))
    
    # Check if there's already an active transaction
    existing = Transaction.query.filter_by(
        listing_id=listing_id,
        buyer_id=current_user.id,
        status=TransactionStatus.REQUESTED
    ).first()
    
    if existing:
        flash('You already have a pending purchase request for this listing.', 'info')
        return redirect(url_for('listings.view', listing_id=listing_id))
    
    # Create transaction
    transaction = Transaction(
        listing_id=listing_id,
        buyer_id=current_user.id,
        seller_id=listing.seller_id,
        purchase_price=listing.asking_price,
        status=TransactionStatus.REQUESTED
    )
    
    db.session.add(transaction)
    db.session.commit()
    
    flash('Purchase request sent to seller.', 'success')
    return redirect(url_for('listings.view', listing_id=listing_id))


@bp.route('/predict-price', methods=['POST'])
def predict_price_endpoint():
    """API endpoint for price prediction."""
    model_data, brand_models, brand_defaults = get_model_data()
    
    data = request.get_json()
    brand = data.get('brand')
    model = data.get('model', '')
    ram = int(data.get('ram', 8))
    storage = int(data.get('storage', 128))
    used_months = int(data.get('used_months', 12))
    battery_health = int(data.get('battery_health', 100))
    
    predicted_price, err = predict_price(
        brand, model, ram, storage, used_months, battery_health,
        model_data, brand_defaults, brand_models
    )
    
    if err:
        return jsonify({'error': err}), 400
    
    return jsonify({'predicted_price': predicted_price})

