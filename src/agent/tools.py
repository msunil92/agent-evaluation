from langchain.tools import tool
from agent.data import users_data
from dotenv import load_dotenv
import logging
from agent.schemas import PurchaseItem
from datetime import date

load_dotenv()


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@tool
def get_user_purchase_history(username: str) -> dict:
    """This tool is used to get the purchase history of a user. If the purchase exists for the user"""

    logging.info(f"Getting purchase history for user: {username}")

    if users_data.get(username):
        return users_data[username]

    return {"status": "No purchase history found for the user"}


@tool 
def calculate_right_refund(username: str, purchase_items: list[PurchaseItem]) -> str:
    """This tool is used to calculate the right refund for a user. It will calculate the total price of the items and return the right refund amount"""

    logging.info(f"Calculating right refund for user: {username} and purchase items: {purchase_items}")

    if users_data.get(username):
        refund_amount = 0
        for item in purchase_items:
            if users_data[username].get(item.name):
                refund_amount += users_data[username][item.name]["price"]

        return f"The right refund amount for the user is {refund_amount}"

    return {"status": "No purchase history found for the user"}



@tool
def issue_refund_ticket(username: str, refund_amount: float) -> str:
    """This tool is used to issue a refund ticket for a user. It will issue a refund ticket for the user and return the ticket number and the amount of the refund"""

    logging.info(f"Issuing refund ticket for user: {username} and refund amount: {refund_amount}")

    return f"The refund ticket number is {refund_amount} for the user {username} and issued successfully"


@tool
def check_current_date(username: str) -> str:
    """This tool is used to check the current date. It will check the current date and return the current date for the user"""

    logging.info(f"Checking current date for the user: {username}")

    return f"The current date is {date.today()} for the user {username}"
