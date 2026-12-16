import asyncio
import time

PIZZA_PRICE = 500

robot_state = {
    "status": "Ожидает заказ",
    "temperature": 22,
    "ingredients": {
        "Тесто": 5,
        "Соус": 5,
        "Сыр": 5,
        "Пепперони": 4,
    },
    "current_pizza": [],
    "orders_completed": 0,
    "cash": 0,
    "card": 0,
}

OVEN_COUNT = 5
BAKE_TIME = 2  # секунд на выпечку

ovens = {
    oven_id: {"busy": False, "pizza": None, "temperature": 22}
    for oven_id in range(1, OVEN_COUNT + 1)
}
bake_tasks = []
orders_history = []

AVAILABLE_TOPPINGS = ["Сыр", "Пепперони", "Соус"]


def get_status():
    return robot_state.copy()


def get_oven_status():
    return {oven_id: info.copy() for oven_id, info in ovens.items()}


def get_orders_history(count=None):
    if count is None:
        return list(orders_history)
    if count <= 0:
        return []
    return list(orders_history[-count:])


def check_ingredients():
    inv = robot_state["ingredients"]
    return inv["Тесто"] > 0 and inv["Соус"] > 0


def start_pizza():
    if robot_state["current_pizza"]:
        return True, "На столе уже есть собранная пицца, можно добавить начинки или отправить в печь."
    if not check_ingredients():
        return False, "Недостаточно ингредиентов для основы"
    robot_state["ingredients"]["Тесто"] -= 1
    robot_state["ingredients"]["Соус"] -= 1
    robot_state["current_pizza"] = ["основа из теста", "Соус"]
    robot_state["status"] = "Раскатываю тесто и наношу соус"
    return True, "Основа для пиццы готова."


def add_topping(topping):
    if topping not in AVAILABLE_TOPPINGS:
        return False, f"Ингредиент {topping} не поддерживается"
    if robot_state["ingredients"].get(topping, 0) <= 0:
        return False, f"Закончился ингредиент: {topping}"
    robot_state["ingredients"][topping] -= 1
    robot_state["current_pizza"].append(topping)
    robot_state["status"] = f"Добавление: {topping}"
    return True, f"Добавлено: {topping}"


def pay(method, cash_given=0):
    if method == "card":
        robot_state["card"] += PIZZA_PRICE
        return True, "Оплата картой прошла!"
    if method == "cash":
        if cash_given < PIZZA_PRICE:
            return False, f"Мало денег, нужно {PIZZA_PRICE} ₽"
        robot_state["cash"] += PIZZA_PRICE
        return True, f"Оплата принята! Сдача: {cash_given - PIZZA_PRICE} ₽"
    return False, "Неверный способ оплаты"


def find_free_oven():
    for oven_id, info in ovens.items():
        if not info["busy"]:
            return oven_id
    return None


async def bake_in_oven(oven_id, composition):
    """Асинхронная корутина: одна печь выпекает одну пиццу."""
    oven = ovens[oven_id]
    oven["busy"] = True
    oven["pizza"] = list(composition)
    oven["temperature"] = 250
    robot_state["status"] = f"Выпекание в печи №{oven_id}"

    await asyncio.sleep(BAKE_TIME)

    oven["temperature"] = 22
    oven["busy"] = False
    oven["pizza"] = None
    robot_state["temperature"] = 22
    robot_state["status"] = "Ожидает заказ"
    robot_state["orders_completed"] += 1

    orders_history.append({
        "number": robot_state["orders_completed"],
        "time": time.strftime("%d.%m.%Y %H:%M:%S"),
        "composition": list(composition),
        "oven": oven_id,
    })

    return {"oven": oven_id, "composition": list(composition)}


def launch_bake(composition, on_done=None):
    """Ставит пиццу в свободную печь как фоновую задачу."""
    oven_id = find_free_oven()
    if oven_id is None:
        return None
    task = asyncio.create_task(bake_in_oven(oven_id, composition))
    bake_tasks.append(task)
    task.add_done_callback(bake_tasks.remove)
    if on_done is not None:
        task.add_done_callback(on_done)
    return oven_id


async def wait_for_ovens():
    if bake_tasks:
        await asyncio.gather(*list(bake_tasks), return_exceptions=True)
        bake_tasks.clear()


def restock_ingredients(amount=5):
    for item in robot_state["ingredients"]:
        robot_state["ingredients"][item] = amount
    robot_state["status"] = "Запасы пополнены"
    return f"Все ингредиенты пополнены до {amount} единиц"
