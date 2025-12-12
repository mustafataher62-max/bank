# viewmodel.py

# **الإصلاحات:** استيراد الكلاسات من الملفات الأخرى
from repository import AccountRepository 
from models import Account
import asyncio 

class HomeViewModel:
    """ يدير منطق الواجهة والبيانات الخاصة بشاشة الصفحة الرئيسية """
    
    def __init__(self, repository: AccountRepository):
        self.repository = repository
        self.accounts = []
        self.is_loading = False
        # قائمة بالوظائف التي سيتم استدعاؤها عند تحديث البيانات
        self.update_listeners = [] 

    def subscribe(self, listener_function):
        """ إضافة دالة للاستماع إلى تحديثات البيانات """
        self.update_listeners.append(listener_function)

    def _notify_listeners(self):
        """ إرسال إشعار للواجهة بحدوث تحديث """
        # يتم تمرير قائمة الحسابات كـ list[Account]
        for listener in self.update_listeners:
            listener(self.accounts, self.is_loading)

    async def load_accounts(self):
        """ جلب البيانات من المستودع وتحديث الحالة """
        self.is_loading = True
        self._notify_listeners()
        
        try:
            self.accounts = await self.repository.get_accounts()
        except Exception as e:
            print(f"ViewModel Error: {e}")
            self.accounts = []
        finally:
            self.is_loading = False
            self._notify_listeners() # إرسال البيانات النهائية للواجهة

    async def handle_visibility_toggle(self, account_id):
        """ معالجة طلب تبديل رؤية الرصيد """
        self.repository.toggle_balance_visibility(account_id)
        # بعد التحديث في المستودع، نعيد تحميل الحسابات لتعكس التغيير
        await self.load_accounts()