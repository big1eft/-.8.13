from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from application import db
from app.models import User
from app.forms import LoginForm, RegistrationForm, UpdateProfileForm, ChangePasswordForm

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('records.dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        # 检查是否是第一个用户，如果是则设为管理员
        is_first_user = User.query.count() == 0
        user = User(username=form.username.data, email=form.email.data, is_admin=is_first_user)
        user.password = form.password.data
        db.session.add(user)
        db.session.commit()
        flash('注册成功！请登录。', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html', title='注册', form=form)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('records.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.verify_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('records.dashboard'))
        flash('登录失败，请检查邮箱和密码。', 'danger')
    return render_template('login.html', title='登录', form=form)

@auth.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = UpdateProfileForm(current_user.username, current_user.email)
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.email = form.email.data
        db.session.commit()
        flash('个人资料已更新！', 'success')
        return redirect(url_for('auth.profile'))
    elif request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
    return render_template('profile.html', title='个人资料', form=form)

@auth.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if current_user.verify_password(form.current_password.data):
            current_user.password = form.new_password.data
            db.session.commit()
            flash('密码已修改！', 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash('当前密码不正确。', 'danger')
    return render_template('change_password.html', title='修改密码', form=form)