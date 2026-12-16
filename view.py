def decor_func(input_func):
    def outer_func(*args, **kwargs):
        print("\n" + "*" * 25)
        input_func(*args, **kwargs)
        print("*" * 25)
    return outer_func


@decor_func
def show_welcome():
    print("Робот пицца-мейкер запущен")


def show_menu():
    print(
        "\nВыберите действие:\n"
        "1. Сделать новую пиццу\n"
        "2. Открыть админ-панель\n"
        "3. Проверить печи\n"
        "0. Выключить робота"
    )


@decor_func
def show_status(state):
    print(
        "Текущий статус робота\n"
        f"Состояние — {state['status']}\n"
        f"Температура печей — {state['temperature']} °C\n"
        f"Выполнено заказов — {state['orders_completed']}\n"
        f"Касса: наличные — {state['cash']} ₽, карта — {state['card']} ₽\n"
        "Остатки ингредиентов:"
    )
    for item, count in state["ingredients"].items():
        print(f"- {item.capitalize()}: {count} шт.")


def show_ovens(oven_status):
    print("\nСостояние печей:")
    for oven_id, info in oven_status.items():
        if info["busy"]:
            print(
                f"- Печь №{oven_id} — занята ({info['temperature']} °C), "
                f"выпекается: {', '.join(info['pizza'])}"
            )
        else:
            print(f"- Печь №{oven_id} — свободна ({info['temperature']} °C)")


@decor_func
def show_order_history(orders):
    print("История заказов")
    if not orders:
        print("Заказов пока нет")
        return
    for order in orders:
        composition = ", ".join(order["composition"])
        print(
            f"Заказ №{order['number']} — {order['time']} — печь №{order['oven']}\n"
            f"Состав — {composition}"
        )


def ask_history_count():
    print("Сколько последних заказов показать?")
    print("Enter — все заказы")
    raw_input = input("> ").strip()
    if not raw_input:
        return None
    if raw_input.isdigit() and int(raw_input) > 0:
        return int(raw_input)
    return -1


def ask_menu_choice():
    return input("Ваш выбор: ").strip()


def ask_password():
    return input("Введите пароль: ").strip()


def ask_toppings(available_toppings):
    toppings_str = ", ".join(available_toppings)
    print(
        f"Доступные топпинги — {toppings_str}\n"
        "Введите нужные ингредиенты через запятую или нажмите Enter для пропуска"
    )
    raw_input = input("> ").strip()
    if not raw_input:
        return []
    return [item.strip().capitalize() for item in raw_input.split(",")]


def ask_payment(price):
    print(f"\nЦена пиццы: {price} ₽. Оплата:\n1. Карта\n2. Наличные")
    return input("Ваш выбор: ").strip()


def ask_cash():
    raw = input("Сколько наличных вносите? ").strip()
    return int(raw) if raw.isdigit() else 0


def show_message(message):
    print(f"Информация — {message}")


def show_error(error_message):
    print(f"Ошибка — {error_message}")


@decor_func
def show_finished_pizza(ingredients_list, oven_id):
    print(
        f"Печь №{oven_id}: пицца готова!\n"
        f"Состав — {', '.join(ingredients_list)}\n"
        "Приятного аппетита!"
    )


def ask_admin_choice():
    print(
        "\nАдмин-панель:\n"
        "1. Посмотреть статус и запасы\n"
        "2. Пополнить запасы\n"
        "3. Посмотреть историю заказов\n"
        "4. Вернуться в главное меню"
    )
    return input("Ваш выбор: ").strip()
