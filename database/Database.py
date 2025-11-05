from typing import NoReturn, Optional
from sqlalchemy import select, ScalarResult, and_, or_, update, delete
from sqlalchemy.dialects.postgresql import Insert
from database.models import Users, Subscribe, PaymentNotifications, PaymentHistory
import time
import json
from datetime import datetime

class Database:
    def __init__(self, session):
        self.session = session

    async def user_exists(self, user_id: int) -> bool | None:
        zapros = select(Users).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        list_employee = employee.fetchmany(1)
        return bool(len(list_employee))

    async def add_user(self, 
                         user_id: int,
                         refer_start: str,
                         free_day: int,
                         email: str = None) -> NoReturn:
        values = {
            'user_id': user_id,
            'refer_start': refer_start,
            'free_day': free_day,
            'email': email
        }

        zapros = Insert(Users).values(**values)
        await self.session.execute(zapros)
        await self.session.commit()

    async def update_user_email(self, user_id: int, email: str):
        zapros = update(Users).where(Users.user_id == user_id).values(email=email)
        await self.session.execute(zapros)
        await self.session.commit()

    async def get_user_email(self, user_id: int):
        zapros = select(Users.email).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()
        
        if otvet_db:
            return otvet_db[0]
        return None

    async def add_dialogs(self, 
                          user_id: int, 
                          dialogs: str):

        zapros = update(Users).where(Users.user_id == user_id).values(dialogs = dialogs)
        await self.session.execute(zapros)
        await self.session.commit() 

    async def get_dialogs(self, user_id: int):
        zapros = select(Users.dialogs).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet
        
    # async def get_free_day(self, user_id: int):
    #     zapros = select(Users.free_day).where(Users.user_id == user_id)
    #     employee = await self.session.execute(zapros)
    #     otvet_db = employee.fetchone()
    #
    #     for otvet in otvet_db:
    #         return otvet
    #
    # async def update_free_day(self,
    #                       user_id: int,
    #                       free_day: int):
    #
    #     zapros = update(Users).where(Users.user_id == user_id).values(free_day = free_day)
    #     await self.session.execute(zapros)
    #     await self.session.commit()
        
    async def get_zapros_count(self, user_id: int):
        zapros = select(Users.zapros_count).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet
        
    async def update_zapros_count(self, 
                          user_id: int, 
                          zapros_count: int):

        zapros = update(Users).where(Users.user_id == user_id).values(zapros_count = zapros_count)
        await self.session.execute(zapros)
        await self.session.commit() 

    async def update_state_user(self, 
                          user_id: int, 
                          state: str):

        zapros = update(Users).where(Users.user_id == user_id).values(state = state)
        await self.session.execute(zapros)
        await self.session.commit() 

    async def get_state_user(self, user_id: int):
        zapros = select(Users.state).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet
        
    async def get_count_in_state_user(self, state: str):
        zapros = select(Users.user_id).where(Users.state == state)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchall()

        return len(otvet_db)

    async def update_review_user(self, 
                          user_id: int, 
                          review: int):

        zapros = update(Users).where(Users.user_id == user_id).values(review = review)
        await self.session.execute(zapros)
        await self.session.commit()

    async def get_review_user(self, user_id: int):
        zapros = select(Users.review).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet

    # Методы для подписок
    async def user_exists_subscribe(self, user_id: int) -> bool | None:
        zapros = select(Subscribe).where(Subscribe.user_id == user_id)
        employee = await self.session.execute(zapros)
        list_employee = employee.fetchmany(1)
        return bool(len(list_employee))
    
    async def get_sub_status(self, user_id: int):
        zapros = select(Subscribe.time_sub).where(Subscribe.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            if otvet > int(time.time()):
                return True
            else:
                return False

    async def get_all_subscribe(self):
        zapros = select(Subscribe)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchall()

        return len(otvet_db)

    async def add_subscribe(self, 
                         user_id: int,
                         time_sub: int) -> NoReturn:
        values = {
            'user_id': user_id,
            'time_sub': time_sub
        }

        zapros = Insert(Subscribe).values(**values)
        await self.session.execute(zapros)
        await self.session.commit()

    async def update_timesub_subscribe(self, 
                          user_id: int, 
                          time_sub: int):

        zapros = update(Subscribe).where(Subscribe.user_id == user_id).values(time_sub = time_sub)
        await self.session.execute(zapros)
        await self.session.commit() 

    async def get_timesub_subscribe(self, user_id: int):
        zapros = select(Subscribe.time_sub).where(Subscribe.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet

    # Новые методы для рекуррентных платежей
    async def save_user_subscription(self, user_id: int, subscription_id: str, token: str = None, card_mask: str = None):
        if await self.user_exists_subscribe(user_id):
            zapros = update(Subscribe).where(Subscribe.user_id == user_id).values(
                subscription_id=subscription_id,
                token=token,
                is_recurring=True,
                card_mask=card_mask,
                updated_at=datetime.utcnow()
            )
        else:
            values = {
                'user_id': user_id,
                'time_sub': int(time.time()) + (30 * 24 * 60 * 60),
                'subscription_id': subscription_id,
                'token': token,
                'is_recurring': True,
                'card_mask': card_mask
            }
            zapros = Insert(Subscribe).values(**values)
        
        await self.session.execute(zapros)
        await self.session.commit()

    async def get_user_subscription(self, user_id: int):
        zapros = select(Subscribe).where(Subscribe.user_id == user_id)
        employee = await self.session.execute(zapros)
        return employee.fetchone()

    async def cancel_user_subscription(self, user_id: int):
        zapros = update(Subscribe).where(Subscribe.user_id == user_id).values(
            is_recurring=False,
            updated_at=datetime.utcnow()
        )
        await self.session.execute(zapros)
        await self.session.commit()

    async def handle_successful_payment(self, user_id: int, amount: float, subscription_id: str = None):
        time_sub = int(time.time()) + (30 * 24 * 60 * 60)
        
        if await self.user_exists_subscribe(user_id):
            current_time = await self.get_timesub_subscribe(user_id)
            if current_time > int(time.time()):
                time_sub = current_time + (30 * 24 * 60 * 60)
            
            await self.update_timesub_subscribe(user_id, time_sub)
        else:
            await self.add_subscribe(user_id, time_sub)
        
        await self.add_payment_history(user_id, amount, 'Completed', subscription_id)

    async def handle_failed_payment(self, user_id: int, transaction_id: str):
        await self.add_payment_history(user_id, 0, 'Failed', transaction_id=transaction_id)

    async def add_payment_history(self, user_id: int, amount: float, status: str, 
                                subscription_id: str = None, transaction_id: str = None):
        values = {
            'user_id': user_id,
            'transaction_id': transaction_id,
            'amount': amount,
            'status': status,
            'subscription_id': subscription_id
        }
        
        zapros = Insert(PaymentHistory).values(**values)
        await self.session.execute(zapros)
        await self.session.commit()

    # Остальные методы (референсы, деньги и т.д.)
    async def get_all_user(self):
        zapros = select(Users.user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchall()

        return len(otvet_db)
        
    async def update_active_user(self, 
                          user_id: int, 
                          active: int):

        zapros = update(Users).where(Users.user_id == user_id).values(active = active)
        await self.session.execute(zapros)
        await self.session.commit()

    async def get_active_user_count(self, active: int):
        zapros = select(Users).where(Users.active == active)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchall()

        return len(otvet_db)

    async def update_refer_url_user(self, 
                          user_id: int, 
                          my_refer_url: str):

        zapros = update(Users).where(Users.user_id == user_id).values(my_refer_url = my_refer_url)
        await self.session.execute(zapros)
        await self.session.commit()

    async def get_refer_url_user(self, user_id: int):
        zapros = select(Users.my_refer_url).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet
        
    async def get_refer_start_user(self, user_id: int):
        zapros = select(Users.refer_start).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet
        
    async def get_user_onrefer(self, my_refer_url: str):
        zapros = select(Users.user_id).where(Users.my_refer_url == my_refer_url)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet
    
    async def get_refer_start_user_count(self, refer_start: str):
        zapros = select(Users.user_id).where(Users.refer_start == refer_start)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchall()

        return len(otvet_db)

    # ДЕНЬГИ НА ВЫВОД
    # ------------------------------------------------------------------------------------------------------------------------------
    async def update_sum_vivod_user(self, 
                          user_id: int, 
                          sum_vivod: int):

        zapros = update(Users).where(Users.user_id == user_id).values(sum_vivod = sum_vivod)
        await self.session.execute(zapros)
        await self.session.commit()

    async def get_sum_vivod_user(self, user_id: int):
        zapros = select(Users.sum_vivod).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet
    # ------------------------------------------------------------------------------------------------------------------------------

    # ВСЕГО ДЕНЕГ
    # ------------------------------------------------------------------------------------------------------------------------------
    async def update_sum_itog_user(self, 
                          user_id: int, 
                          sum_itog: int):

        zapros = update(Users).where(Users.user_id == user_id).values(sum_itog = sum_itog)
        await self.session.execute(zapros)
        await self.session.commit()

    async def get_sum_itog_user(self, user_id: int):
        zapros = select(Users.sum_itog).where(Users.user_id == user_id)
        employee = await self.session.execute(zapros)
        otvet_db = employee.fetchone()

        for otvet in otvet_db:
            return otvet
    # ------------------------------------------------------------------------------------------------------------------------------
    async def get_user_subscription(self, user_id: int):
        zapros = select(Subscribe).where(Subscribe.user_id == user_id)
        employee = await self.session.execute(zapros)
        result = employee.fetchone()
        if result:
            return result[0]
        return None

    async def cancel_user_subscription(self, user_id: int):
        zapros = update(Subscribe).where(Subscribe.user_id == user_id).values(
            is_recurring=False,
            updated_at=datetime.utcnow()
        )
        await self.session.execute(zapros)
        await self.session.commit()
