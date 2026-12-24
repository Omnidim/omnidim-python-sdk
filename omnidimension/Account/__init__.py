from typing import Any, Dict, Optional


class Account():
    def __init__(self, client):
        """
        Initialize the Account client with a reference to the main API client.

        Args:
            client: The main API client instance.
        """
        self.client = client

    def balance(self):
        """
        Get the wallet balance for the organization this API key belongs to,
        along with the minutes it buys, the active plan, concurrency headroom,
        and auto-recharge settings.

        Reads the caller's own organization. There is no parameter for reading
        another account; resellers use the reseller endpoints for a client's
        figures.

        The API key's user needs Billing access in the organization, or the
        request fails with 403.

        A balance at or below zero does not always mean calls will stop.
        Check `plan["is_usage_based"]` first: such an organization keeps
        placing calls and is metered to its payment method instead.

        `estimated_minutes_remaining` is an estimate at today's voice-AI rate,
        `None` where no rate is set, and 0 when the balance buys nothing
        (including when it is negative). It excludes telephony: phone calls
        also pay telephony out of the same balance, so for phone calls the
        real figure is lower.

        `auto_recharge["amount_usd"]` is headroom above the threshold, not a
        fixed top-up: a recharge restores the balance to
        `threshold_usd + amount_usd`.

        Returns:
            dict: Response containing the account balance details.

        Example:
            wallet = client.account.balance()["json"]
            print(wallet["balance"]["amount"], wallet["estimated_minutes_remaining"])
        """
        return self.client.get("account/balance")

    def get_plan_and_addons(self, user_id: Optional[int] = None) -> Dict[str, Any]:
        params = {'user_id': user_id} if user_id is not None else None
        return self.client.get("account/plan", params=params)

    def get_balance_history(self, date_from: Optional[str] = None, date_to: Optional[str] = None,
                            page: int = 1, page_size: int = 50) -> Dict[str, Any]:
        params = {'pageno': page, 'pagesize': page_size}
        window = {'date_from': date_from, 'date_to': date_to}
        params.update({k: v for k, v in window.items() if v is not None})
        return self.client.get("account/balance/history", params=params)

    def list_payments(self, page: int = 1, page_size: int = 50) -> Dict[str, Any]:
        return self.client.get("account/payments",
                               params={'pageno': page, 'pagesize': page_size})

    def get_referrals(self) -> Dict[str, Any]:
        return self.client.get("referrals")

    def list_support_cases(self, page: int = 1, page_size: int = 30) -> Dict[str, Any]:
        return self.client.get("support/cases",
                               params={'pageno': page, 'pagesize': page_size})

    def get_support_case(self, case_number: str) -> Dict[str, Any]:
        return self.client.get(f"support/cases/{case_number}")

    def get_public_pricing(self) -> Dict[str, Any]:
        return self.client.get("pricing")
