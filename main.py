from collections import UserDict
from datetime import datetime
import pickle

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
        pass

class Phone(Field):
    def valid_phone_num(self):
        if len(self.value) < 10:
            raise ValueError("The number must be at least 10 numbers")
        else:
            return self.value
            

class Birthday(Field):
    def __init__(self, value):
        try:
            self.birthday_date = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

class Record:
    def __init__(self, name, phones=None, birthday=None):
        self.name = Name(name)
        self.phones = phones if phones is not None else []
        self.birthday = None if not birthday else birthday

    def add_phone(self, phone):
        valid_phone = Phone(phone).valid_phone_num()
        self.phones.append(valid_phone)

    def remove_phone(self, phone):
        if phone in self.phones:
            self.phones.remove(phone)
        else:
            print("Номера не існує")
            
    def edit_phone(self, old_phone, new_phone):
        valid_phone = Phone(new_phone).valid_phone_num()
        if old_phone in self.phones:
            index = self.phones.index(old_phone)
            self.phones[index] = valid_phone
        else:
            print("Номера не існує") 

    def find_phone(self, phone):
        if phone in self.phones:
            return phone
        else:
            print("Номера не існує") 

    def add_birthday(self, date):
        valid_date = Birthday(date)
        self.birthday = valid_date.birthday_date

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p for p in self.phones)}, birthday: {self.birthday}"

class AddressBook(UserDict):
    def add_record(self, contact):
        # self.data[contact.name.value] = contact.phones
        self.data[contact.name.value] = {
            "phones": contact.phones,
            "birthday": contact.birthday
        }

    def find(self, name):
            if self.data.get(name):
                return Record(name, self.data[name]["phones"], self.data[name]["birthday"])
            else:
                return None
        
    def show_all(self):
        return self.data

    def delete(self, name):
            self.data.pop(name)

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        new_list = []
        for name, birthday in self.data.items():
            birthday_date = birthday['birthday']
            # Якщо у нашого контакту немає ДН, то пропускаємо
            if not birthday_date:
                continue
            
            birthday_this_year = datetime(month=birthday_date.month, day=birthday_date.day, year=today.year).date()
            birthday_within_a_week = 0 <= (birthday_this_year - today).days <= 7

            if birthday_within_a_week:
                congratulation_date = datetime.strftime(birthday_this_year, "%Y-%m-%d")
                new_list.append({"name": name, "congratulation_date": congratulation_date})

        return new_list
        
def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as err:
            return err
        except IndexError:
            return "Select a contact name."
        except KeyError:
            return "Contact not found."
        except Exception as err:
            return err

    return inner

def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args

@input_error
def add_contact(args, book: AddressBook):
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
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    message = "Contact change."
    if record is None:
        message = "Wrong contact."
    # Якщо в нас немає номерів
    if not record.phones:
        message = "There are no phone numbers."
    elif old_phone in record.phones:
        record.edit_phone(old_phone, new_phone)
        book.add_record(record)
    elif old_phone not in record.phones:
        message = "This number does not exist."
    return message

@input_error
def show_phone(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if not record:
        return f"{name} such contact does not exist."
    if not record.phones:
        return f"{record.name} doesn't have numbers"
    else:
        return f"{record.name} has such numbers {record.phones}"
    
@input_error
def show_all(book: AddressBook):
    contacts = book.show_all()
    if not contacts:
        print("You have no contacts.")
    for name, other in contacts.items():
        print(f"Name: {name}, Phone: {other['phones']}, Birthday: {other['birthday']}")

@input_error
def add_birthday(args, book: AddressBook):
    name, birthday_date, *_ = args
    record = book.find(name)
    record.add_birthday(birthday_date)
    book.add_record(record)
    return "Done!"

@input_error
def show_birthday(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if not record.birthday:
        return "Birthday not found"
    else:
        return f"{name}`s birthday is in {record.birthday}"
@input_error
def birthdays(book: AddressBook):
    birthdays = book.get_upcoming_birthdays()
    if not birthdays:
        print("There are no birthdays in the coming days.")
        return
    else:
        for birthday in birthdays:
            print(f'{birthday["name"]} will have a birthday in {birthday["congratulation_date"]}')


def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()  # Повернення нової адресної книги, якщо файл не знайдено

def main():
    book = load_data()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            save_data(book)
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            show_all(book)

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            birthdays(book)

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()