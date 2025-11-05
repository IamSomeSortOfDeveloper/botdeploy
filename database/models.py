from sqlalchemy import Column, Integer, Text, BigInteger, Boolean, DateTime, Float
from datetime import datetime

from database.base import Base

class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, unique=True)
    refer_start = Column(Text, nullable=True)
    my_refer_url = Column(Text, nullable=True)
    active = Column(Integer, nullable=True, default=1)
    dialogs = Column(Text, nullable=True)
    sum_vivod = Column(BigInteger, default=0)
    sum_itog = Column(BigInteger, default=0)
    free_day = Column(Integer, nullable=True)
    zapros_count = Column(Integer, default=2)
    state = Column(Text, nullable=True)
    review = Column(Integer, default=0)
    email = Column(Text, nullable=True)

class Subscribe(Base):
    __tablename__ = 'subscribe'

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, unique=True)
    time_sub = Column(BigInteger, unique=False)
    subscription_id = Column(Text, nullable=True)
    token = Column(Text, nullable=True)
    is_recurring = Column(Boolean, default=False)
    card_mask = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PaymentNotifications(Base):
    __tablename__ = 'payment_notifications'

    id = Column(Integer, primary_key=True)
    transaction_id = Column(Text, unique=True)
    user_id = Column(BigInteger)
    amount = Column(Float)
    currency = Column(Text, default='RUB')
    status = Column(Text)
    subscription_id = Column(Text, nullable=True)
    token = Column(Text, nullable=True)
    email = Column(Text, nullable=True)
    processed = Column(Boolean, default=False)
    raw_data = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class PaymentHistory(Base):
    __tablename__ = 'payment_history'

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger)
    transaction_id = Column(Text)
    amount = Column(Float)
    currency = Column(Text, default='RUB')
    status = Column(Text)
    subscription_id = Column(Text, nullable=True)
    payment_method = Column(Text, default='cloudpayments')
    created_at = Column(DateTime, default=datetime.utcnow)