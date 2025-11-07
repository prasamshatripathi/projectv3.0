"""
Utility functions for the smartphone price predictor application.
"""
import pandas as pd
import numpy as np
import os
import pickle
from sklearn.preprocessing import StandardScaler


def load_model_data():
    """Load the saved model and processed dataframe from the data directory."""
    # Get the project root directory (parent of app directory)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    model_path = os.path.join(project_root, 'data', 'smartphone_price_predictor.pkl')
    dataset_path = os.path.join(project_root, 'data', 'Smartphones_cleaned_dataset.csv')
    
    # Load the model - handle both dict and direct model object
    with open(model_path, 'rb') as f:
        loaded = pickle.load(f)
    
    # Check if it's a dictionary or a model object
    if isinstance(loaded, dict):
        # If it's a dict, extract model (could be 'model', 'lr', 'rf', etc.)
        model = loaded.get('model') or loaded.get('lr') or loaded.get('rf') or loaded.get('rf_expanded')
        scaler = loaded.get('scaler')
    else:
        # If it's directly a model object
        model = loaded
        scaler = None
    
    if model is None:
        raise ValueError("Could not find model in pickle file. Expected dict with 'model' key or direct model object.")
    
    # Load the original dataset for brand/model mapping and defaults
    df_original = pd.read_csv(dataset_path)
    
    # Process the dataset similar to notebook
    df_processed = df_original.copy()
    
    # Fill missing values
    for col in df_processed.columns:
        if df_processed[col].dtype == 'object':
            df_processed[col] = df_processed[col].fillna(df_processed[col].mode()[0] if not df_processed[col].mode().empty else '')
        else:
            df_processed[col] = df_processed[col].fillna(df_processed[col].median())
    
    # Replace boolean strings
    df_processed.replace({'TRUE': 1, 'FALSE': 0}, inplace=True)
    
    return {
        'model': model,
        'scaler': scaler,
        'processed_data': df_processed,
        'original_data': df_original
    }


def initialize_brand_data(df_processed):
    """
    Build brand -> models mapping and brand-level defaults to fill missing features.
    
    Args:
        df_processed: Processed dataframe from the model
        
    Returns:
        tuple: (brand_models dict, brand_defaults dict)
    """
    brand_models = {}
    brand_defaults = {}
    
    # Get unique brands
    brands = sorted(df_processed['brand_name'].dropna().unique())
    
    for brand in brands:
        # Get models for this brand (if model column exists)
        if 'model' in df_processed.columns:
            models = sorted(df_processed[df_processed['brand_name'] == brand]['model'].dropna().unique().tolist())
        else:
            models = []
        brand_models[brand] = models
        
        # Get subset for this brand
        subset = df_processed[df_processed['brand_name'] == brand]
        
        # Compute defaults (mode for categorical, median for numeric)
        defaults = {}
        
        # Categorical defaults
        if 'os' in subset.columns:
            defaults['os'] = subset['os'].mode().iloc[0] if not subset['os'].mode().empty else df_processed['os'].mode().iloc[0] if not df_processed['os'].mode().empty else 'Android'
        
        if 'processor_brand' in subset.columns:
            defaults['processor_brand'] = subset['processor_brand'].mode().iloc[0] if not subset['processor_brand'].mode().empty else df_processed['processor_brand'].mode().iloc[0] if not df_processed['processor_brand'].mode().empty else 'Qualcomm'
        
        # Numeric defaults
        numeric_cols = ['screen_size', 'battery_capacity', 'processor_speed', 'refresh_rate', 
                        'num_rear_cameras', 'num_front_cameras', 'rating', 'num_cores',
                        'fast_charging', 'primary_camera_rear', 'primary_camera_front',
                        'extended_upto', 'resolution_width', 'resolution_height']
        
        for numcol in numeric_cols:
            if numcol in subset.columns:
                defaults[numcol] = float(subset[numcol].median()) if not subset[numcol].isna().all() else float(df_processed[numcol].median()) if numcol in df_processed.columns else 0.0
        
        # Boolean defaults
        bool_cols = ['has_5g', 'has_nfc', 'has_ir_blaster', 'fast_charging_available', 'extended_memory_available']
        for boolcol in bool_cols:
            if boolcol in subset.columns:
                defaults[boolcol] = int(subset[boolcol].mode().iloc[0]) if not subset[boolcol].mode().empty else int(df_processed[boolcol].mode().iloc[0]) if boolcol in df_processed.columns else 0
        
        brand_defaults[brand] = defaults
    
    return brand_models, brand_defaults


def make_sample_from_user(brand, model, ram_gb, storage_gb, used_months, battery_health, df_processed, brand_defaults, brand_models):
    """
    Create a feature vector for the model using the user's inputs plus brand-level defaults.
    
    Args:
        brand: Brand name
        model: Model name (optional)
        ram_gb: RAM capacity in GB
        storage_gb: Storage capacity in GB
        used_months: Used time in months
        battery_health: Battery health percentage
        df_processed: Processed dataframe
        brand_defaults: Dictionary of brand defaults
        brand_models: Dictionary of brand models
        
    Returns:
        tuple: (sample DataFrame, error message or None)
    """
    if brand not in brand_models:
        return None, "unknown_brand"
    
    defaults = brand_defaults[brand]
    
    # Create a single-row dataframe matching the structure of df_processed
    # This will be processed the same way as training data
    sample_dict = {
        'brand_name': brand,
        'model': model or '',
        'rating': defaults.get('rating', 80.0),
        'has_5g': defaults.get('has_5g', 1),
        'has_nfc': defaults.get('has_nfc', 1),
        'has_ir_blaster': defaults.get('has_ir_blaster', 0),
        'processor_brand': defaults.get('processor_brand', 'Qualcomm'),
        'num_cores': defaults.get('num_cores', 8.0),
        'processor_speed': defaults.get('processor_speed', 2.5),
        'battery_capacity': defaults.get('battery_capacity', 4000.0),
        'fast_charging_available': defaults.get('fast_charging_available', 1),
        'fast_charging': defaults.get('fast_charging', 50.0),
        'ram_capacity': float(ram_gb),
        'internal_memory': float(storage_gb),
        'screen_size': defaults.get('screen_size', 6.5),
        'refresh_rate': defaults.get('refresh_rate', 120),
        'num_rear_cameras': defaults.get('num_rear_cameras', 3.0),
        'num_front_cameras': defaults.get('num_front_cameras', 1.0),
        'os': defaults.get('os', 'Android'),
        'primary_camera_rear': defaults.get('primary_camera_rear', 48.0),
        'primary_camera_front': defaults.get('primary_camera_front', 12.0),
        'extended_memory_available': defaults.get('extended_memory_available', 1),
        'extended_upto': defaults.get('extended_upto', 1024.0),
        'resolution_width': defaults.get('resolution_width', 1080),
        'resolution_height': defaults.get('resolution_height', 2400),
    }
    
    # Create DataFrame matching df_processed structure
    sample = pd.DataFrame([sample_dict])
    
    return sample, None


def predict_price(brand, model_name, ram_gb, storage_gb, used_months, battery_health, model_data, brand_defaults, brand_models):
    """
    Predict price for a phone listing.
    
    Args:
        brand: Brand name
        model_name: Model name
        ram_gb: RAM capacity in GB
        storage_gb: Storage capacity in GB
        used_months: Used time in months
        battery_health: Battery health percentage
        model_data: Dictionary containing model and processed_data
        brand_defaults: Dictionary of brand defaults
        brand_models: Dictionary of brand models
        
    Returns:
        tuple: (predicted_price, error_message or None)
    """
    df_processed = model_data['processed_data']
    ml_model = model_data['model']
    scaler = model_data.get('scaler')
    
    # Create sample
    sample, err = make_sample_from_user(
        brand, model_name, ram_gb, storage_gb, used_months, battery_health,
        df_processed, brand_defaults, brand_models
    )
    
    if err:
        return None, err
    
    # The model expects the same features as training
    # We need to ensure the feature order matches
    try:
        # Process sample the same way as training data
        # First, encode categorical variables
        sample_processed = sample.copy()
        
        # Encode brand_name
        brands = sorted(df_processed['brand_name'].dropna().unique())
        if 'brand_name' in sample_processed.columns:
            brand_value = sample_processed['brand_name'].iloc[0]
            brand_index = brands.index(brand_value) if brand_value in brands else 0
            sample_processed['brand_name_encoded'] = brand_index
        
        # Encode os
        os_values = sorted(df_processed['os'].dropna().unique())
        if 'os' in sample_processed.columns:
            os_value = sample_processed['os'].iloc[0]
            os_index = os_values.index(os_value) if os_value in os_values else 0
            sample_processed['os_encoded'] = os_index
        
        # Encode processor_brand
        proc_brands = sorted(df_processed['processor_brand'].dropna().unique())
        if 'processor_brand' in sample_processed.columns:
            proc_value = sample_processed['processor_brand'].iloc[0]
            proc_index = proc_brands.index(proc_value) if proc_value in proc_brands else 0
            sample_processed['processor_brand_encoded'] = proc_index
        
        # Use exact feature order that scaler expects (from training)
        # This order must match exactly what was used during training
        scaler_features = ['brand_name_encoded', 'os_encoded', 'processor_brand_encoded', 
                          'ram_capacity', 'internal_memory', 'screen_size', 'battery_capacity', 
                          'num_rear_cameras', 'num_front_cameras', 'processor_speed', 
                          'has_5g', 'has_nfc', 'has_ir_blaster', 'refresh_rate']
        
        # Create feature vector with exact columns in exact order
        sample_features = pd.DataFrame()
        for col in scaler_features:
            if col in sample_processed.columns:
                sample_features[col] = sample_processed[col]
            else:
                # Default values for missing features
                default_values = {
                    'ram_capacity': float(ram_gb),
                    'internal_memory': float(storage_gb),
                }
                sample_features[col] = default_values.get(col, 0)
        
        # If scaler exists, use it (for models that require scaling)
        if scaler is not None:
            sample_scaled = scaler.transform(sample_features)
        else:
            sample_scaled = sample_features.values if isinstance(sample_features, pd.DataFrame) else sample_features
        
        # Get base prediction
        # Handle both numpy array and DataFrame inputs
        if hasattr(ml_model, 'predict'):
            base_prediction = ml_model.predict(sample_scaled)
            # Handle both single value and array response
            if isinstance(base_prediction, (np.ndarray, list)):
                base_prediction = base_prediction[0] if len(base_prediction) > 0 else base_prediction
            base_prediction = float(base_prediction)
        else:
            return None, "Model object does not have predict method"
        
        # Apply depreciation (10% per year)
        used_time_years = used_months / 12.0
        depreciation_rate_per_year = 0.10
        age_factor = max(0.0, 1.0 - depreciation_rate_per_year * used_time_years)
        
        # Apply battery health factor
        battery_factor = max(0.0, battery_health / 100.0)
        
        # Calculate adjusted price
        adjusted = base_prediction * age_factor * battery_factor
        
        # Round price
        rounded = round_price_last_two_digits(adjusted)
        
        return int(rounded), None
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        return None, f"Prediction error: {str(e)}\nDetails: {error_details}"


def round_price_last_two_digits(price):
    """
    Round price by looking at last two digits: if >=50 round up to next 100, else round down.
    
    Args:
        price: Price to round
        
    Returns:
        int: Rounded price
    """
    try:
        p = int(round(price))
    except Exception:
        return price
    last2 = p % 100
    if last2 >= 50:
        p = p + (100 - last2)
    else:
        p = p - last2
    return p
