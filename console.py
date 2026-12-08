import requests
import json

API_BASE = "http://127.0.0.1:8000"

HEADERS = {
    "NameOfuser": "Alin",
    "AgeOfUser": "21"
}


def print_response(resp):
    try:
        print(json.dumps(resp, indent=4))
    except:
        print(resp)



def show_menu_items():
    url = f"{API_BASE}/menu"
    response = requests.get(url, headers=HEADERS)
    print_response(response.json())


def add_menu_item():
    name = input("Enter item name: ")
    price = float(input("Enter item price: "))

    data = {"name": name, "price": price}
    url = f"{API_BASE}/menu/add"
    response = requests.post(url, json=data, headers=HEADERS)
    print_response(response.json())


def update_menu_item():
    item_id = int(input("Enter item ID to update: "))
    name = input("Enter new name: ")
    price = float(input("Enter new price: "))

    data = {"name": name, "price": price}
    url = f"{API_BASE}/menu/{item_id}"
    response = requests.put(url, json=data, headers=HEADERS)
    print_response(response.json())


def delete_menu_item():
    item_id = int(input("Enter item ID to delete: "))
    url = f"{API_BASE}/menu/{item_id}"
    response = requests.delete(url, headers=HEADERS)
    print_response(response.json())



def show_orders():
    url = f"{API_BASE}/orders"
    response = requests.get(url, headers=HEADERS)
    print_response(response.json())


def add_order():
    customer = input("Customer name: ")
    item_id = int(input("Menu Item ID: "))
    qty = int(input("Quantity: "))

    data = {"customer": customer, "item_id": item_id, "qty": qty}
    url = f"{API_BASE}/orders/add"
    response = requests.post(url, json=data, headers=HEADERS)
    print_response(response.json())


def update_order():
    order_id = int(input("Enter order ID to update: "))
    customer = input("New customer name: ")
    item_id = int(input("New item ID: "))
    qty = int(input("New quantity: "))

    data = {"customer": customer, "item_id": item_id, "qty": qty}
    url = f"{API_BASE}/orders/{order_id}"
    response = requests.put(url, json=data, headers=HEADERS)
    print_response(response.json())


def delete_order():
    order_id = int(input("Enter order ID to delete: "))
    url = f"{API_BASE}/orders/{order_id}"
    response = requests.delete(url, headers=HEADERS)
    print_response(response.json())


def main_menu():
    while True:
        print("\n*** CAFE MANAGEMENT SYSTEM ***")
        print("1. Show Menu Items")
        print("2. Add Menu Item")
        print("3. Update Menu Item")
        print("4. Delete Menu Item")
        print("5. Show Orders")
        print("6. Add Order")
        print("7. Update Order")
        print("8. Delete Order")
        print("9. Exit")

        choice = input("\nEnter choice: ")

        if choice == "1":
            show_menu_items()
        elif choice == "2":
            add_menu_item()
        elif choice == "3":
            update_menu_item()
        elif choice == "4":
            delete_menu_item()
        elif choice == "5":
            show_orders()
        elif choice == "6":
            add_order()
        elif choice == "7":
            update_order()
        elif choice == "8":
            delete_order()
        elif choice == "9":
            print("Exiting...")
            break
        else:
            print("Invalid choice! Try again.")


if __name__ == "__main__":
    main_menu()


"""python -m uvicorn api:my_app --reload
"""