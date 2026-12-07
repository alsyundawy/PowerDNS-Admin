from datetime import datetime, timezone

from flask import current_app

from .base import db


def _naive_utcnow():
    """Return current UTC time as naive datetime compatible with legacy schemas."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class History(db.Model):
    __table_args__ = (db.Index("ix_history_domain_id_created_on", "domain_id", "created_on"),)
    id = db.Column(db.Integer, primary_key=True)
    # format of msg field must not change. History traversing is done using part of the msg field
    msg = db.Column(db.String(256))
    detail = db.Column(db.Text())
    created_by = db.Column(db.String(128))
    created_on = db.Column(db.DateTime, index=True, default=_naive_utcnow)
    domain_id = db.Column(db.Integer, db.ForeignKey("domain.id", ondelete="SET NULL"), nullable=True)

    def __init__(self, id=None, msg=None, detail=None, created_by=None, domain_id=None):
        self.id = id
        self.msg = msg
        self.detail = detail
        self.created_by = created_by
        self.domain_id = domain_id

    def __repr__(self):
        return "<History {0}>".format(self.msg)

    def add(self):
        """
        Add an event to history table
        """
        h = History()
        h.msg = self.msg
        h.detail = self.detail
        h.created_by = self.created_by
        h.domain_id = self.domain_id
        db.session.add(h)
        db.session.commit()

    def remove_all(self):
        """
        Remove all history from DB
        """
        try:
            db.session.query(History).delete()
            db.session.commit()
            current_app.logger.info("Removed all history")
            return True
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Cannot remove history")
            return False
