# repository.py

import asyncio

class AccountRepository:
    """ محاكاة للاتصال بقاعدة البيانات أو API لجلب البيانات """
    def __init__(self, initial_data):
        # نستخدم نسخة محلية قابلة للتعديل للحالة (State)
        self._accounts = initial_data[:] 

    # محاكاة لطلب شبكة غير متزامن (Asynchronous)
    async def get_accounts(self):
        print("Repo: Fetching accounts...")
        await asyncio.sleep(0.5) # محاكاة لتأخير الشبكة
        return self._accounts[:]

    def toggle_balance_visibility(self, account_id):
        """ تبديل حالة إخفاء/إظهار الرصيد """
        for account in self._accounts:
            if account.id == account_id:
                account.is_visible = not account.is_visible
                print(f"Repo: Account {account_id} visibility toggled to {account.is_visible}")
                return True
        return False