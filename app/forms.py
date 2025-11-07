"""
WTForms for SmartResell platform.
"""
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SelectField, IntegerField, TextAreaField, SubmitField, DecimalField, BooleanField, RadioField
from wtforms.validators import DataRequired, Email, Length, NumberRange, ValidationError, EqualTo, Optional
from app.models import User, UserType


class RegistrationForm(FlaskForm):
    """User registration form."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    password_confirm = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=20)])
    user_type = SelectField('I want to', choices=[
        (UserType.BUYER.value, 'Buy phones'),
        (UserType.SELLER.value, 'Sell phones')
    ], validators=[DataRequired()])
    submit = SubmitField('Register')
    
    def validate_email(self, email):
        """Check if email already exists."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different email or login.')


class LoginForm(FlaskForm):
    """User login form."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = RadioField('Remember Me', choices=[('0', 'No'), ('1', 'Yes')], default='0')
    submit = SubmitField('Login')


class ListingForm(FlaskForm):
    """Create/Edit listing form."""
    brand = StringField('Brand', validators=[DataRequired()])
    model = StringField('Model', validators=[DataRequired()])
    ram_capacity = SelectField('RAM (GB)', choices=[
        (2, '2 GB'), (3, '3 GB'), (4, '4 GB'), (6, '6 GB'),
        (8, '8 GB'), (12, '12 GB'), (16, '16 GB')
    ], coerce=int, validators=[DataRequired()])
    internal_memory = SelectField('Storage (GB)', choices=[
        (2, '2 GB'), (4, '4 GB'), (8, '8 GB'), (16, '16 GB'),
        (32, '32 GB'), (64, '64 GB'), (128, '128 GB'),
        (256, '256 GB'), (512, '512 GB'), (1024, '1 TB')
    ], coerce=int, validators=[DataRequired()])
    used_time_months = IntegerField('Used Time (months)', validators=[
        DataRequired(),
        NumberRange(min=1, max=60, message='Used time must be between 1 and 60 months.')
    ])
    battery_health = IntegerField('Battery Health (%)', validators=[
        DataRequired(),
        NumberRange(min=0, max=100, message='Battery health must be between 0 and 100%.')
    ])
    condition_description = TextAreaField('Condition Description', validators=[
        DataRequired(),
        Length(min=10, max=1000, message='Description must be between 10 and 1000 characters.')
    ])
    asking_price = DecimalField('Asking Price (NPR)', validators=[
        DataRequired(),
        NumberRange(min=0, message='Price must be positive.')
    ], places=2)
    contact_number = StringField('Contact Number (Optional)', validators=[
        Optional(),
        Length(max=20, message='Contact number must be less than 20 characters.')
    ], description='Leave empty to use your account phone number')
    show_contact = SelectField('Show Contact Number', choices=[
        ('True', 'Yes - Show my contact number to buyers'),
        ('False', 'No - Hide my contact number')
    ], default='True', validators=[Optional()])
    images = FileField('Images', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Only image files are allowed.')
    ], render_kw={'multiple': True})
    submit = SubmitField('Create Listing')


class SearchFilterForm(FlaskForm):
    """Search and filter form for listings."""
    search = StringField('Search', validators=[Optional()])
    brand = SelectField('Brand', choices=[('', 'All Brands')], validators=[Optional()])
    min_price = DecimalField('Min Price (NPR)', validators=[Optional()], places=2)
    max_price = DecimalField('Max Price (NPR)', validators=[Optional()], places=2)
    min_ram = SelectField('Min RAM (GB)', choices=[
        ('', 'Any'), (2, '2 GB'), (4, '4 GB'), (6, '6 GB'),
        (8, '8 GB'), (12, '12 GB'), (16, '16 GB')
    ], validators=[Optional()])
    min_storage = SelectField('Min Storage (GB)', choices=[
        ('', 'Any'), (32, '32 GB'), (64, '64 GB'), (128, '128 GB'),
        (256, '256 GB'), (512, '512 GB')
    ], validators=[Optional()])
    sort_by = SelectField('Sort By', choices=[
        ('date_desc', 'Newest First'),
        ('date_asc', 'Oldest First'),
        ('price_asc', 'Price: Low to High'),
        ('price_desc', 'Price: High to Low')
    ], default='date_desc', validators=[Optional()])
    submit = SubmitField('Search')


class PasswordResetRequestForm(FlaskForm):
    """Password reset request form."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Request Password Reset')


class PasswordResetForm(FlaskForm):
    """Password reset form."""
    password = PasswordField('New Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    password_confirm = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    submit = SubmitField('Reset Password')

