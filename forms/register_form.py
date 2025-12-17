from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from flask_wtf.file import FileField
from wtforms.validators import DataRequired, Email

class RegisterForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    mobile = StringField('Mobile')
    location_city = StringField('City')
    location_state = StringField('State')
    location_country = StringField('Country')
    profession = StringField('Profession')
    expertise_level = SelectField('Expertise Level', choices=[('beginner','Beginner'),('intermediate','Intermediate'),('expert','Expert')])
    role = SelectField('Role', choices=[('user','User'),('consultant','Consultant')])
    password = PasswordField('Password', validators=[DataRequired()])
    picture = FileField('Profile Picture')
    submit = SubmitField('Register')
