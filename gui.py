# gui_app.py

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.progressbar import ProgressBar
from kivy.core.window import Window
from kivy.metrics import dp

# استيراد المكونات التي أنشأناها
from models import ACCOUNTS_DATA, Account
from repository import AccountRepository
from viewmodel import HomeViewModel

import asyncio
import threading

# تحديد حجم النافذة لمحاكاة الهاتف المحمول (اختياري)
Window.size = (360, 640) 

class AccountCard(BoxLayout):
    """ مكون واجهة لبطاقة حساب واحدة """
    def __init__(self, account: Account, vm: HomeViewModel, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 15
        self.spacing = 5
        self.size_hint_y = None
        self.height = dp(120)
        self.account = account
        self.vm = vm
        self.background_color = [1, 1, 1, 1]  # خلفية بيضاء

        # معلومات الحساب
        self.add_widget(Label(text=account.type, 
                              halign='right', size_hint_x=1,
                              color=[0.1, 0.1, 0.1, 1]))

        # صف الرصيد مع زر التبديل
        balance_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(30))
        
        # زر تبديل الرؤية
        visibility_button = Button(
            text='👁️' if account.is_visible else '🔒',
            size_hint_x=None, width=dp(40),
            on_press=self.toggle_visibility
        )
        balance_row.add_widget(visibility_button)
        
        # عرض الرصيد
        self.balance_label = Label(
            text=self.get_balance_text(),
            halign='right', 
            font_size='20sp', 
            bold=True, 
            color=[0, 0.47, 0.75, 1] # لون أزرق
        )
        balance_row.add_widget(self.balance_label)

        balance_row.add_widget(Widget(size_hint_x=0.1)) # مسافة فاصلة

        self.add_widget(balance_row)
        
        self.add_widget(Label(text=f"XXXX XXX XXX {account.last_four_digits}", 
                              halign='right', size_hint_x=1,
                              color=[0.5, 0.5, 0.5, 1], font_size='12sp'))

    def get_balance_text(self):
        """ يحدد النص المعروض للرصيد بناءً على حالة الرؤية """
        if self.account.is_visible:
            return f"{self.account.balance:,.2f} {self.account.currency}"
        else:
            return f"****** {self.account.currency}"

    def toggle_visibility(self, instance):
        """ استدعاء وظيفة الـ ViewModel عند الضغط على الزر """
        # يتم تشغيل وظيفة الـ ViewModel بشكل غير متزامن
        asyncio.run_coroutine_threadsafe(
            self.vm.handle_visibility_toggle(self.account.id),
            loop=asyncio.get_event_loop()
        )

class ServicesGrid(GridLayout):
    """ شبكة أيقونات الخدمات (التحويل، الدفع، إلخ) """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cols = 4
        self.padding = 10
        self.spacing = 10
        self.size_hint_y = None
        self.height = dp(200)

        services = ["شحن المحفظة", "متجر الكروت", "تمويل QR", "دفع الفواتير", "كشف الحساب", "تحويل داخلي", "صراف آلي"]

        for name in services:
            service_item = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(80))
            
            # أيقونة (مجرد زر ملون هنا)
            icon_button = Button(
                text="💳", font_size='25sp',
                background_color=[0, 0.47, 0.75, 1], 
                size_hint_y=0.7
            )
            service_item.add_widget(icon_button)
            
            # اسم الخدمة
            service_item.add_widget(Label(text=name, font_size='10sp', size_hint_y=0.3, color=[0.1, 0.1, 0.1, 1]))
            
            self.add_widget(service_item)


class HomeScreenView(BoxLayout):
    """ الشاشة الرئيسية للتطبيق (الـ View الكامل) """
    def __init__(self, vm: HomeViewModel, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.vm = vm
        
        # 1. شريط التحميل (يتم إخفاؤه في الوضع الطبيعي)
        self.loading_bar = ProgressBar(max=100, value=50, size_hint_y=None, height=dp(5), opacity=0)
        self.add_widget(self.loading_bar)

        # 2. منطقة المحتوى القابلة للتمرير
        self.scroll_view = ScrollView()
        self.content_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10, padding=10)
        self.content_container.bind(minimum_height=self.content_container.setter('height'))
        
        # إضافة حاوية الحسابات والخدمات
        self.accounts_container = BoxLayout(orientation='vertical', spacing=10)
        self.content_container.add_widget(self.accounts_container)
        
        self.content_container.add_widget(Label(text="الخدمات", font_size='18sp', bold=True, color=[0, 0.47, 0.75, 1], size_hint_y=None, height=dp(40), halign='right'))
        self.content_container.add_widget(ServicesGrid())
        
        self.scroll_view.add_widget(self.content_container)
        self.add_widget(self.scroll_view)

        # ربط الـ View بالـ ViewModel
        self.vm.subscribe(self.ui_listener)
        
        # بدء عملية جلب البيانات
        asyncio.run_coroutine_threadsafe(
            self.vm.load_accounts(),
            loop=asyncio.get_event_loop()
        )

    def ui_listener(self, accounts: list[Account], is_loading: bool):
        """ يتم استدعاؤها من الـ ViewModel لتحديث الواجهة """
        
        # 1. تحديث حالة التحميل
        self.loading_bar.opacity = 1 if is_loading else 0
        
        # 2. تحديث قائمة بطاقات الحسابات
        self.accounts_container.clear_widgets() # إزالة القديم
        
        if accounts:
            for account in accounts:
                self.accounts_container.add_widget(
                    AccountCard(account=account, vm=self.vm, background_color=[0.95, 0.95, 0.95, 1])
                )
        
        # إعادة حساب الارتفاع بعد تحديث البطاقات
        self.content_container.height = self.content_container.minimum_height


class BankingApp(App):
    """ تطبيق Kivy الرئيسي """
    def build(self):
        # إعداد المكونات الرئيسية (حقن التبعية)
        self.repo = AccountRepository(ACCOUNTS_DATA)
        self.vm = HomeViewModel(self.repo)
        self.root_view = HomeScreenView(self.vm)
        return self.root_view

    def on_start(self):
        """ بدء حلقة asyncio في خيط منفصل لتجنب تجميد الواجهة """
        self.loop = asyncio.get_event_loop()
        self.thread = threading.Thread(target=self.start_loop)
        self.thread.start()

    def start_loop(self):
        """ تشغيل حلقة asyncio """
        self.loop.run_forever()

    def on_stop(self):
        """ إيقاف حلقة asyncio عند إغلاق التطبيق """
        self.loop.stop()


# تشغيل التطبيق
if __name__ == '__main__':
    BankingApp().run()