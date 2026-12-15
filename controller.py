import model
import view
import time

def on_bake_done(task):
    """Колбэк завершения задачи-печи: сообщает о готовой пицце."""
    try:
        result = task.result()
    except Exception:
        view.show_error("Печь сломалась во время выпечки!")
        return
    view.show_finished_pizza(result["composition"], result["oven"])

async def handle_make_pizza():
    # Готовим основу
    success, msg = model.start_pizza()
    if not success:
        view.show_error(msg)
        return
    view.show_message(msg)

    # Выбираем и добавляем начинки
    chosen_toppings = view.ask_toppings(model.AVAILABLE_TOPPINGS)
    for topping in chosen_toppings:
        if topping:
            ok, top_msg = model.add_topping(topping)
            if ok:
                view.show_message(top_msg)
            else:
                view.show_error(top_msg)

    # Отправляем в свободную печь (не блокируя робота)
    composition = list(model.robot_state["current_pizza"])
    oven_id = model.launch_bake(composition)
    if oven_id is None:
        # Пиццу не теряем — она осталась в current_pizza
        view.show_error("Все печи заняты, подождите завершения выпечки")
        return
    model.robot_state["current_pizza"] = []
    view.show_message(f"Пицца отправлена в печь №{oven_id}")

def handle_show_status():
    current_state = model.get_status()
    view.show_status(current_state)

def handle_show_ovens():
    view.show_ovens(model.get_oven_status())

def handle_restock():
    msg = model.restock_ingredients()
    view.show_message(msg)

def handle_show_history():
    count = view.ask_history_count()
    if count == -1:
        view.show_error("Нужно ввести целое положительное число или пустую строку")
        return
    orders = model.get_orders_history(count)
    view.show_order_history(orders)

async def run_robot():
    view.show_welcome()
    while True:
        view.show_menu()
        choice = view.ask_menu_choice()

        if choice == "1":
            await handle_make_pizza()

        elif choice == "2":
            # Админ-панель
            password = input('Введите пароль: ')
            if password == '1':
                print('Здравствуйте, администратор!')
                while True:
                    admin_choice = view.ask_admin_choice()
                    if admin_choice == '1':
                        handle_show_status()
                    elif admin_choice == '2':
                        handle_restock()
                    elif admin_choice == '3':
                        handle_show_history()
                    elif admin_choice == '4':
                        break
                    else:
                        view.show_error("Неизвестная команда в админ-панели")
            else:
                view.show_error('!!!Неверный пароль!!!')

        elif choice == "3":
            handle_show_ovens()

        elif choice == "0":
            if model.bake_tasks:
                view.show_message("Дожидаемся печей перед выключением...")
                await model.wait_for_ovens()
            view.show_message("Выключение...")
            time.sleep(1)
            view.show_message("Система выключена")
            break

        else:
            view.show_error("Неизвестная команда")
