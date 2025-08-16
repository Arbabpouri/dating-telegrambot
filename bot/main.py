import os
import logging
from dotenv import load_dotenv
from settings.database import default_data
from handlers import *


def main():
    load_dotenv()
    logging.basicConfig(
        filename="log.log",
        filemode="a",
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )
    logger = logging.getLogger(__name__)

    print("Bot Runned")
    client.run_until_disconnected()


if __name__ == "__main__":

    try:
        default_data()
        main()
    except Exception as e:
        print("Error in run bot :", e)
