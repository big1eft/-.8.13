from datetime import datetime
from application import db

class Device(db.Model):
    device_code = db.Column(db.String(20), primary_key=True)
    device_name = db.Column(db.String(100), nullable=False)
    device_type = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # 关联测试记录
    test_records = db.relationship('TestRecord', backref='device', lazy=True)

    def __repr__(self):
        return f"Device('{self.device_code}', '{self.device_name}', '{self.device_type}')"