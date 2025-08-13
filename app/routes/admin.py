from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from application import db
from app.models import User, Device, TestRecord, Mark

admin = Blueprint('admin', __name__)

@admin.route('/admin/users')
@login_required
def manage_users():
    if not current_user.is_admin:
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('records.dashboard'))
    users = User.query.all()
    admin_count = User.query.filter_by(is_admin=True).count()
    return render_template('admin_users.html', title='用户管理', users=users, admin_count=admin_count)

@admin.route('/admin/user/<int:user_id>/toggle_admin', methods=['POST'])
@login_required
def toggle_admin(user_id):
    if not current_user.is_admin:
        if request.is_json:
            return jsonify({'success': False, 'message': '您没有管理员权限。'}), 403
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('records.dashboard'))
    # 不能修改自己的权限
    if user_id == current_user.id:
        if request.is_json:
            return jsonify({'success': False, 'message': '不能修改自己的管理员权限。'}), 400
        flash('不能修改自己的管理员权限。', 'danger')
        return redirect(url_for('admin.manage_users'))
    user = User.query.get_or_404(user_id)
    # 确保至少保留一个管理员
    admin_count = User.query.filter_by(is_admin=True).count()
    if user.is_admin and admin_count <= 1:
        if request.is_json:
            return jsonify({'success': False, 'message': '必须至少保留一个管理员账户。'}), 400
        flash('必须至少保留一个管理员账户。', 'danger')
        return redirect(url_for('admin.manage_users'))
    user.is_admin = not user.is_admin
    db.session.commit()
    message = f'已{"授予" if user.is_admin else "撤销"}用户 {user.username} 的管理员权限。'
    if request.is_json:
        return jsonify({'success': True, 'message': message})
    flash(message, 'success')
    return redirect(url_for('admin.manage_users'))

@admin.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        if request.is_json:
            return jsonify({'success': False, 'message': '您没有管理员权限。'}), 403
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('records.dashboard'))
    # 不能删除自己
    if user_id == current_user.id:
        if request.is_json:
            return jsonify({'success': False, 'message': '不能删除自己的账户。'}), 400
        flash('不能删除自己的账户。', 'danger')
        return redirect(url_for('admin.manage_users'))
    user = User.query.get_or_404(user_id)
    # 确保至少保留一个管理员
    if user.is_admin:
        admin_count = User.query.filter_by(is_admin=True).count()
        if admin_count <= 1:
            if request.is_json:
                return jsonify({'success': False, 'message': '必须至少保留一个管理员账户。'}), 400
            flash('必须至少保留一个管理员账户。', 'danger')
            return redirect(url_for('admin.manage_users'))
    username = user.username
    db.session.delete(user)
    db.session.commit()
    message = f'已删除用户 {username}。'
    if request.is_json:
        return jsonify({'success': True, 'message': message})
    flash(message, 'success')
    return redirect(url_for('admin.manage_users'))

@admin.route('/admin/api_docs')
@login_required
def api_docs():
    if not current_user.is_admin:
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('records.dashboard'))
    return render_template('api_docs.html', title='API接口文档')

@admin.route('/admin/devices')
@login_required
def manage_devices():
    if not current_user.is_admin:
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('records.dashboard'))
    devices = Device.query.all()
    return render_template('manage_devices.html', title='设备管理', devices=devices)

@admin.route('/admin/device/<string:device_code>/delete', methods=['POST'])
@login_required
def delete_device(device_code):
    if not current_user.is_admin:
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('records.dashboard'))
    device = Device.query.get_or_404(device_code)
    # 删除相关的测试记录和标记
    records = TestRecord.query.filter_by(device_code=device_code).all()
    for record in records:
        marks = Mark.query.filter_by(device_code=device_code, serial_number=record.serial_number).all()
        for mark in marks:
            db.session.delete(mark)
        db.session.delete(record)
    db.session.delete(device)
    db.session.commit()
    flash(f'已删除设备 {device_code} 及其相关记录。', 'success')
    return redirect(url_for('admin.manage_devices'))

@admin.route('/admin/batch_delete', methods=['POST'])
@login_required
def batch_delete():
    if not current_user.is_admin:
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('records.dashboard'))
    record_ids = request.form.getlist('record_ids')
    if not record_ids:
        flash('请选择要删除的记录。', 'danger')
        return redirect(url_for('records.home'))
    for record_id in record_ids:
        device_code, serial_number = record_id.split('-')
        record = TestRecord.query.filter_by(device_code=device_code, serial_number=serial_number).first()
        if record:
            # 删除相关的标记
            marks = Mark.query.filter_by(device_code=device_code, serial_number=serial_number).all()
            for mark in marks:
                db.session.delete(mark)
            db.session.delete(record)
    db.session.commit()
    flash(f'已成功删除 {len(record_ids)} 条记录。', 'success')
    return redirect(url_for('records.home'))