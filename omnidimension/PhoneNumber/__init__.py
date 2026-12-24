from typing import Any, Dict, Optional


class PhoneNumber():
    def __init__(self, client):
        """
        Initialize the PhoneNumber client with a reference to the main API client.
        
        Args:
            client: The main API client instance.
        """
        self.client = client

    def list(self, page=1, page_size=30, user_id=None):
        """
        Get all phone numbers for the authenticated user.

        Args:
            page (int): Page number for pagination (default: 1).
            page_size (int): Number of items per page (default: 30).
            user_id (int): Reseller accounts only, names the client to act on.
                Omit it to act on your own account (optional).

        Returns:
            dict: Response containing the list of phone numbers.
        """
        params = {
            'pageno': page,
            'pagesize': page_size
        }
        if user_id is not None:
            params['user_id'] = user_id
        return self.client.get("phone_number/list", params=params)

    def search(self, region, pattern=None, page=1, limit=20, user_id=None, carrier=None):
        """
        Search for phone numbers available for purchase in a region.

        Args:
            region (str): Region to search for available numbers.
            pattern (str): Number pattern to match (optional).
            page (int): Page number for pagination (default: 1).
            limit (int): Number of items per page (default: 20).
            user_id (int): Reseller accounts only, names the client to act on.
                Omit it to act on your own account (optional).
            carrier (str): Carrier to search under; valid values depend on
                region and are not fixed by this SDK. Every region currently
                requires one: an omitted or unknown carrier gets rejected by
                the API, which replies with the valid carriers for that
                region so you can retry (optional).

        Returns:
            dict: Response containing matching phone numbers.

        Raises:
            ValueError: If region is not provided.
        """
        if not region:
            raise ValueError("region is required.")

        params = {'region': region}
        if pattern is not None:
            params['pattern'] = pattern
        if page is not None:
            params['page'] = page
        if limit is not None:
            params['limit'] = limit
        if user_id is not None:
            params['user_id'] = user_id
        if carrier is not None:
            params['carrier'] = carrier
        return self.client.get("phone_number/search", params=params)

    def purchase(self, region, phone_number, user_id=None, idempotency_key=None, carrier=None):
        """
        Purchase a phone number in a region.

        Args:
            region (str): Region of the phone number.
            phone_number (str): The phone number to purchase.
            user_id (int): Reseller accounts only, names the client to act on.
                Omit it to act on your own account (optional).
            idempotency_key (str): Key to safely retry the purchase without
                double-charging; a replayed key returns the original order
                with "replayed": true (optional).
            carrier (str): Carrier the number belongs to; valid values depend
                on region and are not fixed by this SDK. Every region
                currently requires one: an omitted or unknown carrier gets
                rejected by the API, which replies with the valid carriers
                for that region so you can retry (optional).

        Returns:
            dict: Response containing the purchase details.

        Raises:
            ValueError: If region or phone_number is not provided.
        """
        if not region:
            raise ValueError("region is required.")
        if not phone_number:
            raise ValueError("phone_number is required.")

        data = {
            'region': region,
            'phone_number': phone_number
        }
        if user_id is not None:
            data['user_id'] = user_id
        if carrier is not None:
            data['carrier'] = carrier

        # Client.post already accepts and forwards headers, so no client.py change is needed.
        headers = {"Idempotency-Key": idempotency_key} if idempotency_key else None
        return self.client.post("phone_number/purchase", data=data, headers=headers)

    def release(self, phone_number, user_id=None):
        """
        Release a previously purchased phone number.

        Args:
            phone_number (str): The phone number to release.
            user_id (int): Reseller accounts only, names the client to act on.
                Omit it to act on your own account (optional).

        Returns:
            dict: Response indicating success or failure.

        Raises:
            ValueError: If phone_number is not provided.
        """
        if not phone_number:
            raise ValueError("phone_number is required.")

        data = {'phone_number': phone_number}
        if user_id is not None:
            data['user_id'] = user_id
        return self.client.post("phone_number/release", data=data)

    def set_auto_renew(self, phone_number, auto_renew, user_id=None):
        """
        Switch auto-renew on or off for a purchased phone number.

        Args:
            phone_number (str): The phone number, in E.164 form.
            auto_renew (bool): Whether the number renews at the end of its term.
            user_id (int, optional): Reseller accounts only, names the client to act on.

        Returns:
            dict: Response containing the number's auto-renew state.

        Raises:
            ValueError: If phone_number is missing or auto_renew is not a boolean.
        """
        if not phone_number:
            raise ValueError("phone_number is required.")
        if not isinstance(auto_renew, bool):
            raise ValueError("auto_renew must be a boolean")
        data = {'phone_number': phone_number, 'auto_renew': auto_renew}
        if user_id is not None:
            data['user_id'] = user_id
        return self.client.post("phone_number/auto_renew", data=data)

    def attach(self, phone_number_id, agent_id, user_id=None):
        """
        Attach a phone number to an agent.

        Args:
            phone_number_id (int): ID of the phone number to attach.
            agent_id (int): ID of the agent to attach the phone number to.
            user_id (int): Reseller accounts only, names the client to act on.
                Omit it to act on your own account (optional).

        Returns:
            dict: Response indicating success or failure.

        Raises:
            ValueError: If phone_number_id or agent_id is not an integer.
        """
        if not isinstance(phone_number_id, int):
            raise ValueError("phone_number_id must be an integer.")
        if not isinstance(agent_id, int):
            raise ValueError("agent_id must be an integer.")

        data = {
            "phone_number_id": phone_number_id,
            "agent_id": agent_id
        }
        if user_id is not None:
            data["user_id"] = user_id

        return self.client.post("phone_number/attach", data=data)
    
    def detach(self, phone_number_id, user_id=None):
        """
        Detach a phone number from any agent it's attached to.

        Args:
            phone_number_id (int): ID of the phone number to detach.
            user_id (int): Reseller accounts only, names the client to act on.
                Omit it to act on your own account (optional).

        Returns:
            dict: Response indicating success or failure.

        Raises:
            ValueError: If phone_number_id is not an integer.
        """
        if not isinstance(phone_number_id, int):
            raise ValueError("phone_number_id must be an integer.")

        data = {
            "phone_number_id": phone_number_id
        }
        if user_id is not None:
            data["user_id"] = user_id

        return self.client.post("phone_number/detach", data=data)

    def import_number(self, provider: str, phone_number: str,
                      details: Optional[Dict[str, Any]] = None, name: Optional[str] = None,
                      agent_id: Optional[int] = None,
                      user_id: Optional[int] = None) -> Dict[str, Any]:
        if not provider:
            raise ValueError("provider is required.")
        if not phone_number:
            raise ValueError("phone_number is required.")

        data = {"provider": provider, "phone_number": phone_number}
        optional = {provider: details, "name": name, "agent_id": agent_id, "user_id": user_id}
        data.update({k: v for k, v in optional.items() if v is not None})

        return self.client.post("phone_number/import", data=data)

    def import_twilio(self, phone_number, account_sid, account_token, name=None):
        """
        Import a number you already own on Twilio.

        Args:
            phone_number (str): The number to import, in E.164 format.
            account_sid (str): Your Twilio account SID.
            account_token (str): Your Twilio auth token.
            name (str): Friendly name for the imported number (optional).

        Returns:
            dict: Response containing the imported number.

        Raises:
            ValueError: If phone_number, account_sid, or account_token is missing.
        """
        if not phone_number:
            raise ValueError("phone_number is required.")
        if not account_sid:
            raise ValueError("account_sid is required.")
        if not account_token:
            raise ValueError("account_token is required.")

        data = {
            "phone_number": phone_number,
            "account_sid": account_sid,
            "account_token": account_token,
        }
        if name is not None:
            data["name"] = name

        return self.client.post("phone_number/import/twilio", data=data)

    def import_exotel(self, exotel_phone_number, exotel_api_key, exotel_api_token,
                      exotel_subdomain, exotel_account_sid, exotel_app_id, name=None):
        """
        Import a number you already own on Exotel.

        Args:
            exotel_phone_number (str): The number to import.
            exotel_api_key (str): Your Exotel API key.
            exotel_api_token (str): Your Exotel API token.
            exotel_subdomain (str): Your Exotel subdomain.
            exotel_account_sid (str): Your Exotel account SID.
            exotel_app_id (str): The Exotel app to route calls through.
            name (str): Friendly name for the imported number (optional).

        Returns:
            dict: Response containing the imported number.

        Raises:
            ValueError: If any required credential or the number is missing.
        """
        required = {
            "exotel_phone_number": exotel_phone_number,
            "exotel_api_key": exotel_api_key,
            "exotel_api_token": exotel_api_token,
            "exotel_subdomain": exotel_subdomain,
            "exotel_account_sid": exotel_account_sid,
            "exotel_app_id": exotel_app_id,
        }
        for field, value in required.items():
            if not value:
                raise ValueError(f"{field} is required.")

        data = dict(required)
        if name is not None:
            data["name"] = name

        return self.client.post("phone_number/import/exotel", data=data)

    def import_sip(self, phone_number, sip_host, sip_trunk_name, name=None,
                   sip_port=None, sip_username=None, sip_password=None,
                   sip_dial_prefix=None, sip_strip_plus=None):
        """
        Import a number served by your own SIP trunk.

        Args:
            phone_number (str): The number to import, in E.164 format.
            sip_host (str): Hostname or IP of the SIP trunk.
            sip_trunk_name (str): Name to identify the trunk by.
            name (str): Friendly name for the imported number (optional).
            sip_port (int): Trunk port. The API defaults to 5060 (optional).
            sip_username (str): Trunk username (optional).
            sip_password (str): Trunk password (optional).
            sip_dial_prefix (str): Digits to prepend when dialing out (optional).
            sip_strip_plus (bool): Strip the leading + before dialing (optional).

        Returns:
            dict: Response containing the imported number.

        Raises:
            ValueError: If phone_number, sip_host, or sip_trunk_name is missing.
        """
        if not phone_number:
            raise ValueError("phone_number is required.")
        if not sip_host:
            raise ValueError("sip_host is required.")
        if not sip_trunk_name:
            raise ValueError("sip_trunk_name is required.")

        data = {
            "phone_number": phone_number,
            "sip_host": sip_host,
            "sip_trunk_name": sip_trunk_name,
        }
        optional = {
            "name": name,
            "sip_port": sip_port,
            "sip_username": sip_username,
            "sip_password": sip_password,
            "sip_dial_prefix": sip_dial_prefix,
            "sip_strip_plus": sip_strip_plus,
        }
        data.update({k: v for k, v in optional.items() if v is not None})

        return self.client.post("phone_number/import/sip", data=data)

    def list_released(self, days: Optional[int] = None, page: int = 1, page_size: int = 50,
                      user_id: Optional[int] = None) -> Dict[str, Any]:
        params = {'pageno': page, 'pagesize': page_size}
        optional = {'days': days, 'user_id': user_id}
        params.update({k: v for k, v in optional.items() if v is not None})
        return self.client.get("phone_number/released", params=params)
