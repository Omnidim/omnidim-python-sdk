import unittest
from unittest.mock import Mock

from omnidimension import Client

RINGCENTRAL = {
    'authorization_id': '803000000001',
    'password': 'pw',
    'outbound_proxy': 'sip60.ringcentral.com:5090',
}


class TestImportNumber(unittest.TestCase):
    def setUp(self) -> None:
        self.client = Client('x' * 12)
        self.request = Mock(return_value={"status": 200, "json": {"id": 3360}})
        self.client.request = self.request

    def sent(self) -> object:
        self.assertEqual(self.request.call_args.args, ("POST", "phone_number/import"))
        return self.request.call_args.kwargs['json_data']

    def test_details_go_under_the_providers_name(self) -> None:
        self.client.phone_number.import_number(
            "ringcentral", "+12025550123", RINGCENTRAL,
            name="Front desk", agent_id=123, user_id=9)
        self.assertEqual(self.sent(), {
            'provider': 'ringcentral', 'phone_number': '+12025550123',
            'ringcentral': RINGCENTRAL, 'name': 'Front desk', 'agent_id': 123, 'user_id': 9})

    def test_only_given_fields_are_sent(self) -> None:
        reply = self.client.phone_number.import_number("voicelink", "+911234567890")
        self.assertEqual(self.sent(), {'provider': 'voicelink', 'phone_number': '+911234567890'})
        self.assertEqual(reply["json"], {"id": 3360})

    def test_provider_and_number_are_required(self) -> None:
        with self.assertRaisesRegex(ValueError, "provider is required"):
            self.client.phone_number.import_number("", "+12025550123")
        with self.assertRaisesRegex(ValueError, "phone_number is required"):
            self.client.phone_number.import_number("twilio", "")
        self.request.assert_not_called()


class TestListPhoneNumberProviders(unittest.TestCase):
    def test_returns_the_providers(self) -> None:
        client = Client('x' * 12)
        client.request = Mock(return_value={"status": 200, "json": {"providers": [], "total": 0}})
        self.assertEqual(client.providers.list_phone_number_providers(), {"providers": [], "total": 0})
        self.assertEqual(client.request.call_args.args, ("GET", "providers/phone_numbers"))


if __name__ == '__main__':
    unittest.main()
