from datetime import datetime
from application import db

class TestRecord(db.Model):
    device_code = db.Column(db.String(20), db.ForeignKey('device.device_code'), primary_key=True, index=True)
    serial_number = db.Column(db.Integer, primary_key=True, index=True)
    test_item = db.Column(db.String(100), nullable=False)
    test_result = db.Column(db.Boolean, nullable=False)
    test_time = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    received_data = db.Column(db.Text)

    def __repr__(self):
        return f"TestRecord('{self.device_code}', '{self.serial_number}', '{self.test_item}', '{self.test_result}')"