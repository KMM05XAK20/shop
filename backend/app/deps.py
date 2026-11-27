from fastapi import Request

from app.bank import BankClient


def get_bank(request: Request) -> BankClient:
    return request.app.state.bank