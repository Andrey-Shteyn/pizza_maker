import asyncio
import controller

if __name__ == "__main__":
    try:
        asyncio.run(controller.run_robot())
    except KeyboardInterrupt:
        print("\nСистема остановлена.")
