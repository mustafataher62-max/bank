# models.py

class Account:
    """ يمثل نموذج حساب مصرفي """
    def __init__(self, id, type, currency, balance, last_four_digits, is_visible=True):
        self.id = id
        self.type = type
        self.currency = currency
        self.balance = balance
        self.last_four_digits = last_four_digits
        self.is_visible = is_visible

    def __repr__(self):
        return f"Account(ID: {self.id}, Type: {self.type}, Balance: {self.balance})"

# بيانات حسابات وهمية
ACCOUNTS_DATA = [
    Account("1", "موظفي الدولة", "د.ل.", 15750.00, "0022"),
    Account("2", "المحفظة الإلكترونية - أفراد", "د.ل.", 485.50, "0010"),
    Account("3", "النقد الأجنبي للأغراض الشخصية", "$", 0.00, "0015", is_visible=False)
]