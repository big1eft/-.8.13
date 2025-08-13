from flask import Blueprint, render_template, redirect, url_for, flash, request, Response, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from application import db
from app.models import TestRecord, Device, Mark, User
from app.forms import TestRecordForm, MarkForm, TestRecordSearchForm
import io
import urllib.parse
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
import json
from flask import current_app

records = Blueprint('records', __name__)

@records.route('/records/batch-add', methods=['POST'])
@login_required
def batch_add_records():
    # 只有管理员可以批量添加记录
    if not current_user.is_admin:
        return jsonify({'status': 'error', 'message': '您没有权限批量添加测试记录。'}), 403

    try:
        # 获取JSON数据
        data = request.get_json()
        if not data or 'records' not in data:
            return jsonify({'status': 'error', 'message': '无效的数据格式，需要包含records数组。'}), 400

        records_data = data['records']
        if not isinstance(records_data, list):
            return jsonify({'status': 'error', 'message': 'records必须是一个数组。'}), 400

        if len(records_data) == 0:
            return jsonify({'status': 'error', 'message': 'records数组不能为空。'}), 400

        # 处理每条记录
        new_records = []
        existing_count = 0
        for record_data in records_data:
            # 检查必要字段
            required_fields = ['device_code', 'serial_number', 'test_item', 'test_result']
            for field in required_fields:
                if field not in record_data:
                    return jsonify({'status': 'error', 'message': f'缺少必要字段: {field}'}), 400

            # 检查记录是否已存在
            existing_record = TestRecord.query.filter_by(
                device_code=record_data['device_code'],
                serial_number=record_data['serial_number']
            ).first()
            if existing_record:
                existing_count += 1
                continue

            # 处理设备
            device = Device.query.get(record_data['device_code'])
            if not device and 'device_name' in record_data and 'device_type' in record_data:
                device = Device(
                    device_code=record_data['device_code'],
                    device_name=record_data['device_name'],
                    device_type=record_data['device_type']
                )
                db.session.add(device)

            # 转换测试结果为布尔值
            test_result_bool = bool(record_data['test_result']) if isinstance(record_data['test_result'], (bool, int)) else (record_data['test_result'].lower() == 'success')

            # 处理测试时间
            test_time = datetime.utcnow()
            if 'test_time' in record_data:
                try:
                    test_time = datetime.strptime(record_data['test_time'], '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    try:
                        test_time = datetime.strptime(record_data['test_time'], '%Y-%m-%dT%H:%M:%S')
                    except ValueError:
                        return jsonify({'status': 'error', 'message': f'测试时间格式无效: {record_data["test_time"]}'}), 400

            # 创建测试记录
            record = TestRecord(
                device_code=record_data['device_code'],
                serial_number=record_data['serial_number'],
                test_item=record_data['test_item'],
                test_result=test_result_bool,
                test_time=test_time,
                received_data=record_data.get('received_data', '')
            )
            new_records.append(record)

        # 批量添加新记录
        if new_records:
            db.session.add_all(new_records)
            db.session.commit()

        return jsonify({
            'status': 'success',
            'message': f'成功添加 {len(new_records)} 条记录，跳过 {existing_count} 条已存在记录。'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500


@records.route('/')
@records.route('/home')
@login_required
def home():
    # 显示最近10条测试记录，按设备编码和序号升序排列
    records = TestRecord.query.order_by(TestRecord.device_code, TestRecord.serial_number).limit(10).all()
    return render_template('home.html', title='首页', records=records)

@records.route('/dashboard')
@login_required
def dashboard():
    # 统计信息
    total = TestRecord.query.count()
    success = TestRecord.query.filter_by(test_result=True).count()
    failure = TestRecord.query.filter_by(test_result=False).count()
    # 所有已标记的记录数
    marked = db.session.query(Mark).distinct(Mark.device_code, Mark.serial_number).count()
    
    # 获取最近5条标记
    recent_marks = Mark.query.order_by(Mark.date_posted.desc()).limit(5).all()
    
    # 近7天测试记录统计
    from datetime import datetime, timedelta
    today = datetime.now().date()
    date_labels = []
    daily_counts = []
    
    for i in range(7):
        date = today - timedelta(days=6 - i)
        date_labels.append(date.strftime('%Y-%m-%d'))
        # 统计当天的记录数
        count = TestRecord.query.filter(
            db.func.date(TestRecord.test_time) == date
        ).count()
        daily_counts.append(count)

    return render_template('dashboard.html', title='仪表盘', total_records=total, success_records=success, failed_records=failure, marked_records=marked, recent_marks=recent_marks, date_labels=date_labels, daily_counts=daily_counts)

@records.route('/record/new', methods=['GET', 'POST'])
@login_required
def new_record():
    # 只有管理员可以添加记录
    if not current_user.is_admin:
        flash('您没有权限添加测试记录。', 'danger')
        return redirect(url_for('records.home'))
    form = TestRecordForm()
    if form.validate_on_submit():
        # 检查设备是否存在，如果不存在则创建
        device = Device.query.get(form.device_code.data)
        if not device:
            device = Device(
                device_code=form.device_code.data,
                device_name=form.device_name.data,
                device_type=form.device_type.data
            )
            db.session.add(device)
            db.session.commit()

        # 检查相同设备编码和序号的记录是否已存在
        existing_record = TestRecord.query.filter_by(
            device_code=form.device_code.data,
            serial_number=form.serial_number.data
        ).first()
        if existing_record:
            flash('该设备编码和序号的测试记录已存在。', 'danger')
            return redirect(url_for('records.new_record'))

        # 将表单中的测试结果字符串转换为布尔值
        test_result_bool = True if form.test_result.data == 'success' else False

        record = TestRecord(
            device_code=form.device_code.data,
            serial_number=form.serial_number.data,
            test_item=form.test_item.data,
            test_result=test_result_bool,
            test_time=form.test_time.data,
            received_data=form.received_data.data
        )
        db.session.add(record)
        db.session.commit()
        flash('测试记录已创建！', 'success')
        return redirect(url_for('records.home'))
    return render_template('new_record.html', title='添加测试记录', form=form)

@records.route('/record/<string:device_code>/<int:serial_number>')
@login_required
def record_detail(device_code, serial_number):
    record = TestRecord.query.filter_by(device_code=device_code, serial_number=serial_number).first_or_404()
    marks = Mark.query.filter_by(device_code=device_code, serial_number=serial_number).order_by(Mark.date_posted.desc()).all()
    form = MarkForm()
    print('Form object created:', form)
    return render_template('record_detail.html', title='记录详情', record=record, marks=marks, form=form)

@records.route('/record/<string:device_code>/<int:serial_number>/update', methods=['GET', 'POST'])
@login_required
def update_record(device_code, serial_number):
    record = TestRecord.query.filter_by(device_code=device_code, serial_number=serial_number).first_or_404()
    # 只有管理员可以更新记录
    if not current_user.is_admin:
        flash('您没有权限更新测试记录。', 'danger')
        return redirect(url_for('records.record_detail', device_code=device_code, serial_number=serial_number))

    device = Device.query.get(device_code)
    form = TestRecordForm()

    if form.validate_on_submit():
        # 更新设备信息（如果有变化）
        if device.device_name != form.device_name.data or device.device_type != form.device_type.data:
            device.device_name = form.device_name.data
            device.device_type = form.device_type.data
            db.session.commit()

        # 更新记录信息
        record.test_item = form.test_item.data
        # 将字符串结果转换为布尔值
        record.test_result = True if form.test_result.data == 'success' else False
        record.test_time = form.test_time.data
        record.received_data = form.received_data.data
        db.session.commit()
        flash('测试记录已更新！', 'success')
        return redirect(url_for('records.record_detail', device_code=device_code, serial_number=serial_number))
    elif request.method == 'GET':
        form.device_code.data = record.device_code
        form.device_name.data = device.device_name
        form.device_type.data = device.device_type
        form.serial_number.data = record.serial_number
        form.test_item.data = record.test_item
        form.test_result.data = 'success' if record.test_result else 'fail'
        form.test_time.data = record.test_time
        form.received_data.data = record.received_data
    return render_template('update_record.html', title='更新测试记录', form=form)

@records.route('/record/<string:device_code>/<int:serial_number>/delete', methods=['POST'])
@login_required
def delete_record(device_code, serial_number):
    record = TestRecord.query.filter_by(device_code=device_code, serial_number=serial_number).first_or_404()
    # 只有管理员可以删除记录
    if not current_user.is_admin:
        if request.is_json:
            return jsonify({'success': False, 'message': '您没有权限删除测试记录。'}), 403
        flash('您没有权限删除测试记录。', 'danger')
        return redirect(url_for('records.record_detail', device_code=device_code, serial_number=serial_number))

    # 删除相关的标记
    marks = Mark.query.filter_by(device_code=device_code, serial_number=serial_number).all()
    for mark in marks:
        db.session.delete(mark)

    db.session.delete(record)
    db.session.commit()

    if request.is_json:
        return jsonify({'success': True, 'message': '测试记录已删除！'})
    flash('测试记录已删除！', 'success')
    return redirect(url_for('records.home'))

@records.route('/delete_records/batch', methods=['POST'])
@login_required
def delete_records_batch():
    # 支持JSON和表单两种提交方式
    if request.is_json:
        record_ids = request.json.get('selected_ids', [])
        if not record_ids:
            return jsonify({'success': False, 'message': '请选择要删除的记录。'}), 400
    else:
        record_ids = request.form.getlist('record_ids')
        if not record_ids:
            flash('请选择要删除的记录。', 'danger')
            return redirect(url_for('records.home'))

    deleted_count = 0
    for record_id in record_ids:
        device_code, serial_number = record_id.split('-')
        record = TestRecord.query.filter_by(
            device_code=device_code,
            serial_number=serial_number
        ).first()
        if record:
            # 删除相关的标记
            marks = Mark.query.filter_by(device_code=device_code, serial_number=serial_number).all()
            for mark in marks:
                db.session.delete(mark)
            db.session.delete(record)
            deleted_count += 1

    db.session.commit()

    if request.is_json:
        return jsonify({'success': True, 'message': f'成功删除 {deleted_count} 条记录。'})
    else:
        flash(f'成功删除 {deleted_count} 条记录。', 'success')
        return redirect(url_for('records.home'))

@records.route('/search_records', methods=['GET', 'POST'])
@login_required
def search_records():
    form = TestRecordSearchForm()
    records = TestRecord.query

    # 处理搜索条件
    if form.validate_on_submit():
        if form.device_code.data:
            records = records.filter(TestRecord.device_code.like(f'%{form.device_code.data}%'))
        if form.serial_number.data:
            records = records.filter(TestRecord.serial_number == form.serial_number.data)
        if form.start_date.data and form.end_date.data:
            # 将结束日期设置为当天的结束时间
            end_date = datetime.combine(form.end_date.data, datetime.max.time())
            records = records.filter(TestRecord.test_time.between(form.start_date.data, end_date))
        elif form.start_date.data:
            records = records.filter(TestRecord.test_time >= form.start_date.data)
        elif form.end_date.data:
            end_date = datetime.combine(form.end_date.data, datetime.max.time())
            records = records.filter(TestRecord.test_time <= end_date)
    else:
        # 默认显示最近100条记录
        records = records.order_by(TestRecord.test_time.desc()).limit(100)

    # 执行查询
    records = records.all()

    return render_template('search_records.html', title='搜索测试记录', form=form, records=records)


@records.route('/export_records/<string:device_code>/<int:serial_number>', methods=['GET'])
@records.route('/export_records/batch', methods=['POST'])
@login_required
def export_records(device_code=None, serial_number=None):
    # 获取要导出的记录ID
    if request.method == 'GET' and device_code and serial_number:
        record_ids = [f'{device_code}-{serial_number}']
    else:
        # 支持JSON和表单两种提交方式
        if request.is_json:
            record_ids = request.json.get('selected_ids', [])
            if not record_ids:
                return jsonify({'success': False, 'message': '请选择要导出的记录。'}), 400
        else:
            record_ids = request.form.get('selected_ids')
            if not record_ids:
                if request.referrer and 'search_records' in request.referrer:
                    flash('请选择要导出的记录。', 'danger')
                    return redirect(url_for('records.search_records'))
                else:
                    flash('请选择要导出的记录。', 'danger')
                    return redirect(url_for('records.home'))
            # 将JSON字符串转换为列表
            import json
            try:
                record_ids = json.loads(record_ids)
            except json.JSONDecodeError:
                if request.referrer and 'search_records' in request.referrer:
                    flash('导出记录ID格式错误。', 'danger')
                    return redirect(url_for('records.search_records'))
                else:
                    flash('导出记录ID格式错误。', 'danger')
                    return redirect(url_for('records.home'))

    # 解析记录ID并按设备编码分组，按序号排序
    records_by_device = {}
    for record_id in record_ids:
        # 按'-'分割record_id
        try:
            device_code, serial_number = record_id.split('-')
            serial_number = int(serial_number)
        except ValueError:
            continue  # 格式错误，跳过

        record = TestRecord.query.filter_by(
            device_code=device_code,
            serial_number=serial_number
        ).first()
        if not record:
            continue  # 如果记录不存在，跳过当前循环

        # 按设备编码分组
        if device_code not in records_by_device:
            records_by_device[device_code] = []
        records_by_device[device_code].append((serial_number, record))

    # 对每个设备编码的记录按序号排序
    for device_code in records_by_device:
        records_by_device[device_code].sort(key=lambda x: x[0])  # 按序号排序

    # 创建PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter), leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
    elements = []
    styles = getSampleStyleSheet()

    # 尝试注册中文字体，如果不存在则使用默认字体
    font_available = False
    try:
        # 尝试注册中文字体
        if os.name == 'nt':
            # Windows系统尝试使用系统字体
            system_font_paths = [
                'C:/Windows/Fonts/simhei.ttf',  # 黑体
                'C:/Windows/Fonts/simsun.ttc',  # 宋体
                'C:/Windows/Fonts/microsoftyahei.ttf',  # 微软雅黑
            ]
            font_path = None
            for path in system_font_paths:
                if os.path.exists(path):
                    font_path = path
                    break

            if font_path:
                pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                styles['Normal'].fontName = 'ChineseFont'
                styles['Heading1'].fontName = 'ChineseFont'
                styles['Heading2'].fontName = 'ChineseFont'
                styles['Heading3'].fontName = 'ChineseFont'
                font_available = True
            else:
                print('Warning: 未找到中文字体，将使用默认字体')
        else:
            print('Warning: 非Windows系统，可能无法正确显示中文')
    except Exception as e:
        print(f'Error loading font: {e}')

    # 添加标题
    title_style = styles['Heading1']
    title_style.alignment = 1  # 居中对齐
    elements.append(Paragraph('串口自动化测试报告', title_style))
    elements.append(Paragraph(f'导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', styles['Normal']))
    elements.append(Paragraph('', styles['Normal']))  # 空行

    # 按设备编码分组展示记录
    for device_code in sorted(records_by_device.keys()):
        sorted_records = records_by_device[device_code]
        if not sorted_records:
            continue

        # 获取设备信息
        device = Device.query.get(device_code)
        device_header = Paragraph(f'设备编码: {device_code} - {device.device_name if device else "无设备名称"}', styles['Heading2'])
        elements.append(device_header)

        # 创建一个整合所有记录信息的表格
        # 表头
        table_data = [['序号', '测试项目', '测试结果', '测试时间', '设备名称', '设备类型', '接收数据', '标记信息']]

        for serial_number, record in sorted_records:
            # 获取标记信息
            marks = Mark.query.filter_by(device_code=device_code, serial_number=serial_number).all()
            mark_info = []
            for mark in marks:
                user = User.query.get(mark.user_id)
                mark_info.append(f'{mark.date_posted.strftime("%Y-%m-%d")}: {mark.content[:20]}...')
            mark_text = '; '.join(mark_info) if mark_info else '无'

            # 测试结果使用不同颜色标识
            test_result_text = '成功' if record.test_result else '失败'

            # 添加记录行
            table_data.append([
                record.serial_number,
                record.test_item,
                test_result_text,
                record.test_time.strftime('%Y-%m-%d %H:%M:%S'),
                device.device_name if device else '',
                device.device_type if device else '',
                record.received_data[:20] + '...' if record.received_data and len(record.received_data) > 20 else (record.received_data or '无'),
                mark_text
            ])

        # 创建表格，调整列宽以适应内容
        table = Table(table_data, colWidths=[30, 80, 50, 100, 70, 70, 90, 120])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if font_available else 'Helvetica'),
            ('FONT SIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')  # 顶部对齐，以便处理多行内容
        ]))

        # 为测试结果添加颜色
        for i, row in enumerate(table_data[1:], start=1):
            if row[2] == '成功':
                table.setStyle(TableStyle([
                    ('BACKGROUND', (2, i), (2, i), colors.lightgreen),
                ]))
            else:
                table.setStyle(TableStyle([
                    ('BACKGROUND', (2, i), (2, i), colors.lightpink),
                ]))

        elements.append(table)
        elements.append(Paragraph('', styles['Normal']))  # 空行

    # 添加页脚
    from reportlab.platypus import PageBreak
    from reportlab.lib.units import inch

    # 构建PDF
    doc.build(elements)
    buffer.seek(0)

    # 对中文文件名进行URL编码
    filename = urllib.parse.quote('串口自动化测试报告.pdf')
    return Response(buffer, mimetype='application/pdf',
                    headers={'Content-Disposition': f'attachment; filename={filename}; filename*=UTF-8''{filename}'})