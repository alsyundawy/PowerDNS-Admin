from flask import current_app

from .base import db


class DomainSetting(db.Model):
    __tablename__ = "domain_setting"
    __table_args__ = (db.Index("ix_domain_setting_domain_setting", "domain_id", "setting"),)
    id = db.Column(db.Integer, primary_key=True)
    domain_id = db.Column(db.Integer, db.ForeignKey("domain.id"))
    domain = db.relationship("Domain", back_populates="settings")
    setting = db.Column(db.String(255), nullable=False)
    value = db.Column(db.String(255))

    def __init__(self, id=None, setting=None, value=None):
        self.id = id
        self.setting = setting
        self.value = value

    def __repr__(self):
        return "<DomainSetting {0} for {1}>".format(self.setting, self.domain.name)

    def __eq__(self, other):
        return type(self) is type(other) and self.setting == other.setting

    def set(self, value):
        try:
            self.value = value
            db.session.commit()
            return True
        except Exception:
            current_app.logger.exception("Unable to set DomainSetting value")
            db.session.rollback()
            return False
