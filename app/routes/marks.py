from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from application import db
from app.models import Mark, TestRecord
from app.forms import MarkForm

marks = Blueprint('marks', __name__)

@marks.route('/mark/new/<string:device_code>/<int:serial_number>', methods=['GET', 'POST'])
@login_required
def new_mark(device_code, serial_number):
    # 检查记录是否存在
    record = TestRecord.query.filter_by(device_code=device_code, serial_number=serial_number).first_or_404()
    form = MarkForm()
    if form.validate_on_submit():
        mark = Mark(
            content=form.content.data,
            user_id=current_user.id,
            device_code=device_code,
            serial_number=serial_number
        )
        db.session.add(mark)
        db.session.commit()
        flash('标记已添加！', 'success')
        return redirect(url_for('records.record_detail', device_code=device_code, serial_number=serial_number))
    return render_template('new_mark.html', title='添加标记', form=form, record=record)

@marks.route('/mark/<int:mark_id>/update', methods=['GET', 'POST'])
@login_required
def update_mark(mark_id):
    mark = Mark.query.get_or_404(mark_id)
    # 只有标记创建者或管理员可以编辑
    if mark.user_id != current_user.id and not current_user.is_admin:
        flash('您没有权限编辑此标记。', 'danger')
        return redirect(url_for('records.record_detail', device_code=mark.device_code, serial_number=mark.serial_number))

    form = MarkForm()
    if form.validate_on_submit():
        mark.content = form.content.data
        db.session.commit()
        flash('标记已更新！', 'success')
        return redirect(url_for('records.record_detail', device_code=mark.device_code, serial_number=mark.serial_number))
    elif request.method == 'GET':
        form.content.data = mark.content
    return render_template('update_mark.html', title='更新标记', form=form, record=TestRecord.query.filter_by(device_code=mark.device_code, serial_number=mark.serial_number).first(), mark=mark)

@marks.route('/mark/<int:mark_id>/delete', methods=['POST'])
@login_required
def delete_mark(mark_id):
    mark = Mark.query.get_or_404(mark_id)
    # 只有标记创建者或管理员可以删除
    if mark.user_id != current_user.id and not current_user.is_admin:
        flash('您没有权限删除此标记。', 'danger')
        return redirect(url_for('records.record_detail', device_code=mark.device_code, serial_number=mark.serial_number))

    device_code = mark.device_code
    serial_number = mark.serial_number
    db.session.delete(mark)
    db.session.commit()
    flash('标记已删除！', 'success')
    return redirect(url_for('records.record_detail', device_code=device_code, serial_number=serial_number))

@marks.route('/my_marks')
@login_required
def my_marks():
    # 查看当前用户添加的所有标记，按创建时间倒序排列
    marks = Mark.query.filter_by(user_id=current_user.id).order_by(Mark.date_posted.desc()).all()
    return render_template('my_marks.html', title='我的标记', marks=marks)