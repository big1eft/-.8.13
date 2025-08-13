from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, TextAreaField, SubmitField, DateTimeField, DateField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

class TestRecordForm(FlaskForm):
    test_time = DateTimeField('测试时间', format='%Y-%m-%d %H:%M:%S', validators=[DataRequired()])
    device_code = StringField('设备编码', validators=[DataRequired(), Length(max=20)])
    device_name = StringField('设备名称', validators=[DataRequired(), Length(max=100)])
    device_type = StringField('设备类型', validators=[DataRequired(), Length(max=50)])
    serial_number = IntegerField('序号', validators=[DataRequired(), NumberRange(min=1)])
    test_item = StringField('测试项目', validators=[DataRequired(), Length(max=100)])
    test_result = SelectField('测试结果', choices=[('success', '成功'), ('fail', '失败')], validators=[DataRequired()])
    received_data = TextAreaField('接收数据')
    submit = SubmitField('提交')


class TestRecordSearchForm(FlaskForm):
    device_code = StringField('设备编码', validators=[Optional(), Length(max=20)])
    serial_number = IntegerField('序号', validators=[Optional(), NumberRange(min=1)])
    start_date = DateField('开始日期', format='%Y-%m-%d', validators=[Optional()])
    end_date = DateField('结束日期', format='%Y-%m-%d', validators=[Optional()])
    submit = SubmitField('搜索')