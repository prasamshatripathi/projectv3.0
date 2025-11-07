"""
Main routes for SmartResell platform.
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import current_user
from app.utils import load_model_data, initialize_brand_data, predict_price
import json

bp = Blueprint('main', __name__)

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


@bp.route('/', methods=['GET', 'POST'])
def home():
    """Home page with price prediction."""
    model_data, brand_models, brand_defaults = get_model_data()
    brands = sorted(brand_models.keys())
    prediction = None
    message = None
    prediction_details = None
    
    # Handle price prediction request
    if request.method == 'POST':
        brand = request.form.get('brand', '').strip()
        model = request.form.get('model', '').strip()
        
        try:
            ram_gb = int(request.form.get('ram', 8))
            storage_gb = int(request.form.get('storage', 128))
            used_months = int(request.form.get('used_months', 12))
            battery_health = int(request.form.get('battery_health', 100))
            
            # Validate inputs
            if not brand:
                message = 'Please enter a brand name.'
            elif brand not in brand_models:
                message = f'Brand "{brand}" not found in our database. Please select from available brands.'
            elif ram_gb < 2 or ram_gb > 32:
                message = 'RAM must be between 2 and 32 GB.'
            elif storage_gb < 16 or storage_gb > 1024:
                message = 'Storage must be between 16 and 1024 GB.'
            elif used_months < 1 or used_months > 60:
                message = 'Used time must be between 1 and 60 months.'
            elif battery_health < 0 or battery_health > 100:
                message = 'Battery health must be between 0 and 100%.'
            else:
                # Get prediction
                predicted_price, err = predict_price(
                    brand, model, ram_gb, storage_gb, used_months, battery_health,
                    model_data, brand_defaults, brand_models
                )
                
                if err:
                    message = f'Error predicting price: {err}'
                else:
                    prediction = predicted_price
                    prediction_details = {
                        'brand': brand,
                        'model': model,
                        'ram': ram_gb,
                        'storage': storage_gb,
                        'used_months': used_months,
                        'battery_health': battery_health
                    }
        except ValueError:
            message = 'Invalid input. Please enter valid numbers.'
        except Exception as e:
            message = f'An error occurred: {str(e)}'
    
    # Show homepage (don't redirect authenticated users - let them use prediction too)
    from app.models import Listing, ListingStatus
    featured_listings = Listing.query.filter(
        Listing.status.in_([ListingStatus.APPROVED, ListingStatus.PENDING])
    ).order_by(Listing.created_at.desc()).limit(6).all()
    
    return render_template('index.html', 
                         featured_listings=featured_listings,
                         brands=brands,
                         brand_models_json=json.dumps(brand_models),
                         prediction=prediction,
                         message=message,
                         prediction_details=prediction_details)
