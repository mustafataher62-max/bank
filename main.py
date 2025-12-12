# main_app.py

import asyncio
# استيراد جميع المكونات
from models import ACCOUNTS_DATA, Account
from repository import AccountRepository
from viewmodel import HomeViewModel

# -----------------
# 4. محاكاة الواجهة (الـ View)
# -----------------
def ui_listener(accounts: list[Account], is_loading: bool):
    """ هذه الدالة تحاكي ما تفعله واجهة المستخدم (Fragment/Activity) """
    
    print("\n--- UI Update ---")
    if is_loading:
        print("  ... جار تحميل بيانات الحسابات ...")
        return

    if not accounts:
        print("  لا توجد حسابات لعرضها.")
        return

    print("  ✔️ الحسابات المحدثة:")
    for acc in accounts:
        balance_display = f"{acc.balance} {acc.currency}" if acc.is_visible else "******"
        print(f"    - {acc.type} ({acc.last_four_digits}): {balance_display}")
    print("------------------")


# -----------------
# 5. التجميع والتنفيذ
# -----------------
async def main():
    # 1. حقن التبعية (Dependency Injection - محاكاة)
    repo = AccountRepository(ACCOUNTS_DATA)
    vm = HomeViewModel(repo)
    
    # 2. ربط الواجهة بمنطق العرض (Subscription)
    vm.subscribe(ui_listener)
    
    # 3. محاكاة فتح التطبيق (جلب البيانات لأول مرة)
    print(">>> (App Start) Loading Initial Accounts...")
    await vm.load_accounts()

    # 4. محاكاة تفاعل المستخدم (الضغط لإخفاء/إظهار الرصيد للحساب الأول)
    print("\n>>> (User Action) Toggling visibility for account 1...")
    await vm.handle_visibility_toggle("1")
    
    # 5. محاكاة تفاعل المستخدم مرة أخرى
    print("\n>>> (User Action) Toggling visibility for account 1 again (should show now)...")
    await vm.handle_visibility_toggle("1")

    # 6. محاكاة جلب البيانات مرة أخرى (مثلاً بعد سحب الشاشة للتحديث)
    print("\n>>> (System Action) Reloading accounts...")
    await vm.load_accounts()


if __name__ == "__main__":
    # تشغيل البرنامج غير المتزامن
    asyncio.run(main())