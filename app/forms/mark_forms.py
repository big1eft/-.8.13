from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField
from wtforms.validators import DataRequired

class MarkForm(FlaskForm):
    content = TextAreaField('标记内容', validators=[DataRequired()])
    submit = SubmitField('提交')