import asyncio
import time

robot_state = {
    "status": "Ожидает заказ",
    "temperature": 22,
    "ingredients": {
        "Тесто": 5,
        "Соус": 5,
        "Сыр": 5,
        "Пепперони": 4
    },
    "current_pizza": [],
    "orders_completed": 0,
}

# Печи: каждая — независимый асинхронный "очаг" выпечки
OVEN_COUNT = 2
BAKE_TIME = 2  # секунд на выпечку

ovens = {
    oven_id: {"busy": False, "pizza": None, "temperature": 22}
    for oven_id in range(1, OVEN_COUNT + 1)
}

# Держим ссылки на запущенные задачи, иначе сборщик мусора их убьёт
bake_tasks = []

# Журнал выполненных заказов
orders_history = []

AVAILABLE_TOPPINGS = ["Сыр", "Пепперони", "Соус"]

def get_status():
    return robot_state.copy()

def get_oven_status():
    return {oven_id: info.copy() for oven_id, info in ovens.items()}

def get_orders_history(count=None):
    # Возвращает последние count заказов (по умолчанию — все)
    if count is None:
        return list(orders_history)
    return list(orders_history[-count:])

def check_ingredients():
    inv = robot_state["ingredients"]
    # Проверяем только то, что нужно для старта
    return inv["Тесто"] > 0 and inv["Соус"] > 0

def start_pizza():
    if not check_ingredients():
        return False, "Недостаточно ингредиентов для основы"

    robot_state["ingredients"]["Тесто"] -= 1
    robot_state["ingredients"]["Соус"] -= 1
    # Основа: тесто + соус. Пепперони добавляем отдельно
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

    await asyncio.sleep(BAKE_TIME)  # асинхронная имитация выпечки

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

def launch_bake(composition):
    """Ставит пиццу в свободную печь как фоновую задачу. Возвращает номер печи или None."""
    oven_id = find_free_oven()
    if oven_id is None:
        return None
    task = asyncio.create_task(bake_in_oven(oven_id, composition))
    bake_tasks.append(task)
    return oven_id

async def wait_for_ovens():
    """Дожидается всех запущенных печей (нужно перед выключением)."""
    if bake_tasks:
        await asyncio.gather(*bake_tasks, return_exceptions=True)
        bake_tasks.clear()

def restock_ingredients(amount=5):
    for item in robot_state["ingredients"]:
        robot_state['ingredients'][item] = amount
    robot_state["status"] = "Запасы пополнены"
    return f"Все ингредиенты пополнены до {amount} единиц"
