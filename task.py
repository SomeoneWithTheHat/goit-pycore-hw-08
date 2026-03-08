import pickle
import datetime
from collections import UserDict

class Field:
    """Базовий клас для полів запису."""
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    """Клас для зберігання імені контакту."""
    pass

class Phone(Field):
    """Клас для зберігання номера телефону з валідацією."""
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(value)

class Birthday(Field):
    """Клас для зберігання дня народження з валідацією формату DD.MM.YYYY."""
    def __init__(self, value):
        try:
            self.value = datetime.datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")

class Record:
    """Клас для зберігання інформації про контакт, включаючи ім'я, телефони та день народження."""
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_number: str):
        """Додає номер телефону до запису."""
        self.phones.append(Phone(phone_number))

    def remove_phone(self, phone_number: str):
        """Видаляє номер телефону з запису."""
        phone_to_remove = self.find_phone(phone_number)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)

    def edit_phone(self, old_phone_number: str, new_phone_number: str):
        """Редагує існуючий номер телефону."""
        phone_to_edit = self.find_phone(old_phone_number)
        if not phone_to_edit:
            raise ValueError(f"Phone number '{old_phone_number}' not found.")
        phone_to_edit.value = new_phone_number

    def find_phone(self, phone_number: str) -> Phone:
        """Знаходить об'єкт телефону за його значенням."""
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None

    def add_birthday(self, birthday_str: str):
        """Додає день народження до запису."""
        self.birthday = Birthday(birthday_str)

    def __str__(self):
        phones_str = '; '.join(p.value for p in self.phones)
        birthday_str = f", birthday: {self.birthday}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {phones_str}{birthday_str}"

class AddressBook(UserDict):
    """Клас для керування адресною книгою."""
    def add_record(self, record: Record):
        """Додає запис до адресної книги."""
        self.data[record.name.value] = record

    def find(self, name: str) -> Record:
        """Знаходить запис за іменем."""
        return self.data.get(name)

    def delete(self, name: str):
        """Видаляє запис за іменем."""
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self) -> list:
        """Повертає список користувачів, яких потрібно привітати на наступному тижні."""
        today = datetime.date.today()
        upcoming_birthdays = []

        for record in self.data.values():
            if not record.birthday:
                continue

            birthday_this_year = record.birthday.value.replace(year=today.year)

            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            days_difference = (birthday_this_year - today).days

            if 0 <= days_difference <= 6:
                congratulation_date = birthday_this_year
                if congratulation_date.weekday() >= 5: # 5 - субота, 6 - неділя
                    days_to_monday = (7 - congratulation_date.weekday())
                    congratulation_date += datetime.timedelta(days=days_to_monday)

                upcoming_birthdays.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                })
        return upcoming_birthdays


def save_data(book, filename="addressbook.pkl"):
    """Зберігає адресну книгу у файл за допомогою pickle."""
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    """Завантажує адресну книгу з файлу. Повертає нову книгу, якщо файл не знайдено."""
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()

def input_error(func):
    """Декоратор для обробки помилок введення користувача."""
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"Error: {e}"
        except KeyError:
            return "Error: Contact not found."
        except IndexError:
            return "Error: Enter the required arguments for the command."
    return inner

@input_error
def add_contact(args, book: AddressBook):
    """Додає контакт або оновлює існуючий, додаючи новий номер телефону."""
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message

@input_error
def change_phone(args, book: AddressBook):
    """Змінює номер телефону для вказаного контакту."""
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record:
        record.edit_phone(old_phone, new_phone)
        return "Phone number updated."
    raise KeyError

@input_error
def show_phone(args, book: AddressBook):
    """Показує телефонні номери для вказаного контакту."""
    name, *_ = args
    record = book.find(name)
    if record:
        return '; '.join(p.value for p in record.phones)
    raise KeyError

@input_error
def add_birthday(args, book: AddressBook):
    """Додає день народження для вказаного контакту."""
    name, birthday_str, *_ = args
    record = book.find(name)
    if record:
        record.add_birthday(birthday_str)
        return "Birthday added."
    raise KeyError

@input_error
def show_birthday(args, book: AddressBook):
    """Показує день народження для вказаного контакту."""
    name, *_ = args
    record = book.find(name)
    if record and record.birthday:
        return str(record.birthday)
    elif record:
        return "Birthday not set for this contact."
    raise KeyError

@input_error
def get_birthdays(args, book: AddressBook):
    """Показує дні народження, які відбудуться протягом наступного тижня."""
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays in the next week."
    result = "Upcoming birthdays:\n"
    for entry in upcoming:
        result += f"{entry['name']}: {entry['congratulation_date']}\n"
    return result.strip()

def show_help():
    """Повертає рядок з довідкою про всі доступні команди."""
    help_text = """
Available commands:
  hello - Greet the bot.
  add [name] [phone] - Add a new contact or a phone number to an existing contact.
  change [name] [old_phone] [new_phone] - Change an existing phone number.
  phone [name] - Show phone numbers for a specific contact.
  all - Show all contacts.
  add-birthday [name] [DD.MM.YYYY] - Add a birthday to a contact.
  show-birthday [name] - Show the birthday for a specific contact.
  birthdays - Show upcoming birthdays in the next week.
  help - Show this help message.
  close / exit - Exit the bot.
    """
    return help_text.strip()

def parse_input(user_input: str) -> tuple[str, list[str]]:
    """Розбирає введений рядок на команду та аргументи."""
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, args

def main():
    """Головна функція для запуску бота."""
    book = load_data()
    print("Welcome to the assistant bot!")
    print("Type 'help' to see all available commands.")

    try:
        while True:
            user_input = input("Enter a command: ")
            command, args = parse_input(user_input)

            if command in ["close", "exit"]:
                print("Good bye!")
                break

            elif command == "hello":
                print("How can I help you?")

            elif command == "help":
                print(show_help())

            elif command == "add":
                print(add_contact(args, book))

            elif command == "change":
                print(change_phone(args, book))

            elif command == "phone":
                print(show_phone(args, book))

            elif command == "all":
                if not book.data:
                    print("The address book is empty.")
                else:
                    for record in book.data.values():
                        print(record)

            elif command == "add-birthday":
                print(add_birthday(args, book))

            elif command == "show-birthday":
                print(show_birthday(args, book))

            elif command == "birthdays":
                print(get_birthdays(args, book))

            else:
                print("Invalid command. Type 'help' to see available commands.")
    finally:
        save_data(book)
        print("Address book saved.")

if __name__ == "__main__":
    main()