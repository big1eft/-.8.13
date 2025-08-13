from datetime import datetime
from application import db

class Mark(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user = db.relationship('User', back_populates='user_marks', lazy=True, overlaps="author,marks")
    content = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    device_code = db.Column(db.String(20), nullable=False)
    serial_number = db.Column(db.Integer, nullable=False)

    # 复合外键关联测试记录
    __table_args__ = (
        db.ForeignKeyConstraint(
            ['device_code', 'serial_number'],
            ['test_record.device_code', 'test_record.serial_number']
        ),
    )

    def __repr__(self):
        return f"Mark('{self.content[:20]}...', '{self.date_posted}')"