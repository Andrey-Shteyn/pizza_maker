import asyncio
import model
import view


def on_bake_done(task):
    try:
        result = task.result()
    except Exception:
        view.show_error("Печь сломалась во время выпечки!")
        return
    view.show_finished_pizza(result["composition"], result["oven"])


async def handle_make_pizza():
    if model.find_free_oven() is None:
        view.show_error("Все печи заняты, подождите завершения выпечки")
        return

    success, msg = model.start_pizza()
    if not success:
        view.show_error(msg)
        return
    view.show_message(msg)

    chosen_toppings = await asyncio.to_thread(
        view.ask_toppings, model.AVAILABLE_TOPPINGS
    )
    for topping in chosen_toppings:
        if topping:
            ok, top_msg = model.add_topping(topping)
            if ok:
                view.show_message(top_msg)
            else:
                view.show_error(top_msg)

    while True:
        pay_choice = await asyncio.to_thread(view.ask_payment, model.PIZZA_PRICE)
        if pay_choice == "1":
            ok, pay_msg = model.pay("card")
            view.show_message(pay_msg)
            break
        elif pay_choice == "2":
            cash = await asyncio.to_thread(view.ask_cash)
            ok, pay_msg = model.pay("cash", cash)
            if ok:
                view.show_message(pay_msg)
                break
            view.show_error(pay_msg)
        else:
            view.show_error("Введите 1 или 2")

    composition = list(model.robot_state["current_pizza"])
    oven_id = model.launch_bake(composition, on_done=on_bake_done)

    if oven_id is None:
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


async def handle_show_history():
    count = await asyncio.to_thread(view.ask_history_count)
    if count == -1:
        view.show_error("Нужно ввести целое положительное число или пустую строку")
        return
    orders = model.get_orders_history(count)
    view.show_order_history(orders)


async def handle_admin_panel():
    password = await asyncio.to_thread(view.ask_password)
    if password != "1":
        view.show_error("!!!Неверный пароль!!!")
        return

    view.show_message("Здравствуйте, администратор!")
    while True:
        admin_choice = await asyncio.to_thread(view.ask_admin_choice)
        if admin_choice == "1":
            handle_show_status()
        elif admin_choice == "2":
            handle_restock()
        elif admin_choice == "3":
            await handle_show_history()
        elif admin_choice == "4":
            break
        else:
            view.show_error("Неизвестная команда в админ-панели")


async def run_robot():
    view.show_welcome()
    while True:
        view.show_menu()
        choice = await asyncio.to_thread(view.ask_menu_choice)

        if choice == "1":
            await handle_make_pizza()
        elif choice == "2":
            await handle_admin_panel()
        elif choice == "3":
            handle_show_ovens()
        elif choice == "0":
            if model.bake_tasks:
                view.show_message("Дожидаемся печей перед выключением...")
                await model.wait_for_ovens()
            view.show_message("Выключение...")
            await asyncio.sleep(1)
            view.show_message("Система выключена")
            break
        else:
            view.show_error("Неизвестная команда")
