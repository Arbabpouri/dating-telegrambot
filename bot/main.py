import os
import logging
import sys
from dotenv import load_dotenv
from settings.database import default_data
from handlers import *


def main():
    load_dotenv()

    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)

    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setLevel(logging.INFO)
    stdout_handler.addFilter(lambda record: record.levelno <= logging.INFO)

    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setLevel(logging.WARNING)

    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    stdout_handler.setFormatter(formatter)
    stderr_handler.setFormatter(formatter)

    logger.addHandler(stdout_handler)
    logger.addHandler(stderr_handler)

    print("Bot Runned")
    client.run_until_disconnected()


if __name__ == "__main__":

    try:
        default_data()
        main()
    except Exception as e:
        print("Error in run bot :", e)
