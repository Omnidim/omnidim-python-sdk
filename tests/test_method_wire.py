import unittest
from unittest.mock import Mock

from omnidimension import Client


class WireCase(unittest.TestCase):
    def setUp(self) -> None:
        self.client = Client('x' * 12)
        self.request = Mock(return_value={"status": 200, "json": {}})
        self.client.request = self.request

    def assert_sent(self, method: str, path: str, **expected: object) -> None:
        call = self.request.call_args
        self.assertEqual(call.args, (method, path))
        sent = {k: v for k, v in call.kwargs.items() if v not in (None, {})}
        self.assertEqual(sent, expected)


class TestChat(WireCase):
    def test_create_session_sends_only_what_is_given(self) -> None:
        self.client.chat.create_session(5)
        self.assert_sent("POST", "chat/sessions/create", json_data={'agent_id': 5})
        self.client.chat.create_session(5, mode="live", custom_variables={'a': 1},
                                        tool_results={})
        self.assert_sent("POST", "chat/sessions/create", json_data={
            'agent_id': 5, 'mode': 'live', 'custom_variables': {'a': 1}, 'tool_results': {}})

    def test_send_message(self) -> None:
        self.client.chat.send_message(9, "Hi")
        self.assert_sent("POST", "chat/sessions/9/message", json_data={'message': 'Hi'})
        self.client.chat.send_message(9, "Hi", tool_results={'t': 1})
        self.assert_sent("POST", "chat/sessions/9/message",
                         json_data={'message': 'Hi', 'tool_results': {'t': 1}})

    def test_end_session(self) -> None:
        self.client.chat.end_session(9)
        self.assert_sent("POST", "chat/sessions/9/end")

    def test_get_session(self) -> None:
        self.client.chat.get_session(9)
        self.assert_sent("GET", "chat/sessions/9")


class TestCallerMemory(WireCase):
    def test_list_callers_sends_only_given_filters(self) -> None:
        self.client.caller_memory.list_callers()
        self.assert_sent("GET", "caller_memory/callers")
        self.client.caller_memory.list_callers(q="a", conflicts="1", offset=0, user_id=3)
        self.assert_sent("GET", "caller_memory/callers",
                         params={'q': 'a', 'conflicts': '1', 'offset': 0, 'user_id': 3})

    def test_get_caller(self) -> None:
        self.client.caller_memory.get_caller(4, user_id=3)
        self.assert_sent("GET", "caller_memory/callers/4", params={'user_id': 3})


class TestAccount(WireCase):
    def test_get_plan_and_addons(self) -> None:
        self.client.account.get_plan_and_addons()
        self.assert_sent("GET", "account/plan")
        self.client.account.get_plan_and_addons(user_id=3)
        self.assert_sent("GET", "account/plan", params={'user_id': 3})

    def test_get_balance_history(self) -> None:
        self.client.account.get_balance_history()
        self.assert_sent("GET", "account/balance/history", params={'pageno': 1, 'pagesize': 50})
        self.client.account.get_balance_history("2026-01-01", "2026-01-31", page=2, page_size=10)
        self.assert_sent("GET", "account/balance/history", params={
            'date_from': '2026-01-01', 'date_to': '2026-01-31', 'pageno': 2, 'pagesize': 10})

    def test_list_payments(self) -> None:
        self.client.account.list_payments(page=2)
        self.assert_sent("GET", "account/payments", params={'pageno': 2, 'pagesize': 50})

    def test_get_referrals(self) -> None:
        self.client.account.get_referrals()
        self.assert_sent("GET", "referrals")

    def test_list_support_cases(self) -> None:
        self.client.account.list_support_cases()
        self.assert_sent("GET", "support/cases", params={'pageno': 1, 'pagesize': 30})

    def test_get_support_case(self) -> None:
        self.client.account.get_support_case("CS-1")
        self.assert_sent("GET", "support/cases/CS-1")

    def test_get_public_pricing(self) -> None:
        self.client.account.get_public_pricing()
        self.assert_sent("GET", "pricing")


class TestAgent(WireCase):
    def test_publish(self) -> None:
        self.client.agent.publish(1)
        self.assert_sent("POST", "agents/1/publish")
        self.client.agent.publish(1, user_id=3)
        self.assert_sent("POST", "agents/1/publish", json_data={'user_id': 3})

    def test_unpublish(self) -> None:
        self.client.agent.unpublish(1, user_id=3)
        self.assert_sent("POST", "agents/1/unpublish", json_data={'user_id': 3})

    def test_publish_version(self) -> None:
        self.client.agent.publish_version(1, 2, user_id=3)
        self.assert_sent("POST", "agents/1/versions/2/publish", json_data={'user_id': 3})

    def test_create_demo_link(self) -> None:
        self.client.agent.create_demo_link(1, "Demo")
        self.assert_sent("POST", "agents/1/demo_links", json_data={'name': 'Demo'})
        self.client.agent.create_demo_link(1, "Demo", description="d", user_id=3)
        self.assert_sent("POST", "agents/1/demo_links",
                         json_data={'name': 'Demo', 'description': 'd', 'user_id': 3})


class TestCalls(WireCase):
    def test_cancel_retries(self) -> None:
        self.client.bulk_call.cancel_retries(1)
        self.assert_sent("POST", "calls/bulk_call/1/cancel_retries")
        self.client.bulk_call.cancel_retries(1, user_id=3)
        self.assert_sent("POST", "calls/bulk_call/1/cancel_retries", json_data={'user_id': 3})

    def test_update_auto_retry(self) -> None:
        self.client.bulk_call.update_auto_retry(1, False)
        self.assert_sent("PUT", "calls/bulk_call/1/auto_retry", json_data={'auto_retry': False})
        self.client.bulk_call.update_auto_retry(1, True, retry_on=['busy'], user_id=3)
        self.assert_sent("PUT", "calls/bulk_call/1/auto_retry",
                         json_data={'auto_retry': True, 'retry_on': ['busy'], 'user_id': 3})

    def test_update_report_variables_can_clear(self) -> None:
        self.client.bulk_call.update_report_variables(1, [], user_id=3)
        self.assert_sent("PUT", "calls/bulk_call/1/report_variables",
                         json_data={'variable_config': [], 'user_id': 3})

    def test_get_call_events(self) -> None:
        self.client.call.get_call_events(7)
        self.assert_sent("GET", "calls/logs/7/events")
        self.client.call.get_call_events(7, user_id=3)
        self.assert_sent("GET", "calls/logs/7/events", params={'user_id': 3})


class TestNumbersAndMarkups(WireCase):
    def test_list_released(self) -> None:
        self.client.phone_number.list_released()
        self.assert_sent("GET", "phone_number/released", params={'pageno': 1, 'pagesize': 50})
        self.client.phone_number.list_released(days=7, page=2, page_size=5, user_id=3)
        self.assert_sent("GET", "phone_number/released",
                         params={'days': 7, 'pageno': 2, 'pagesize': 5, 'user_id': 3})

    def test_list_markups(self) -> None:
        self.client.reseller.list_markups()
        self.assert_sent("GET", "reseller/markups")

    def test_set_markup(self) -> None:
        self.client.reseller.set_markup("p", 0)
        self.assert_sent("POST", "reseller/markups", json_data={'product': 'p', 'percent': 0})
        self.client.reseller.set_markup("p", 12.5, organization_id=8)
        self.assert_sent("POST", "reseller/markups",
                         json_data={'product': 'p', 'percent': 12.5, 'organization_id': 8})

    def test_remove_markup(self) -> None:
        self.client.reseller.remove_markup(4)
        self.assert_sent("POST", "reseller/markups/remove", json_data={'id': 4})


class TestIntegrations(WireCase):
    def test_get_integration(self) -> None:
        self.client.integrations.get_integration(2)
        self.assert_sent("GET", "integrations/2")
        self.client.integrations.get_integration(2, user_id=3)
        self.assert_sent("GET", "integrations/2", params={'user_id': 3})

    def test_list_calendly_event_types(self) -> None:
        self.client.integrations.list_calendly_event_types(2, user_id=3)
        self.assert_sent("GET", "integrations/2/calendly-event-types", params={'user_id': 3})

    def test_update_calendly_integration(self) -> None:
        self.client.integrations.update_calendly_integration(2, "u", user_id=3)
        self.assert_sent("PATCH", "integrations/calendly/2",
                         json_data={'event_type_uri': 'u'}, params={'user_id': 3})

    def test_update_custom_api_integration(self) -> None:
        self.client.integrations.update_custom_api_integration(2, url="u", headers=[])
        self.assert_sent("PATCH", "integrations/custom-api/2",
                         json_data={'url': 'u', 'headers': []})


class TestWorkflow(WireCase):
    def test_list_executions(self) -> None:
        self.client.workflow.list_executions(1)
        self.assert_sent("GET", "workflows/1/executions")
        self.client.workflow.list_executions(1, state="failed", call_sid="c", limit=5, user_id=3)
        self.assert_sent("GET", "workflows/1/executions", params={
            'state': 'failed', 'call_sid': 'c', 'limit': 5, 'user_id': 3})

    def test_cancel_executions(self) -> None:
        self.client.workflow.cancel_executions(1, [4, 5], user_id=3)
        self.assert_sent("POST", "workflows/1/executions/cancel",
                         json_data={'execution_ids': [4, 5], 'user_id': 3})


class TestWhatsAppNumbers(WireCase):
    def test_create_template(self) -> None:
        self.client.whatsapp.create_template(1, "n", "en", "utility", "Hi", footer="f")
        self.assert_sent("POST", "whatsapp/numbers/1/templates", json_data={
            'name': 'n', 'language': 'en', 'category': 'utility', 'body': 'Hi', 'footer': 'f'})

    def test_delete_template(self) -> None:
        self.client.whatsapp.delete_template(1, 2)
        self.assert_sent("DELETE", "whatsapp/numbers/1/templates/2")

    def test_get_number_settings(self) -> None:
        self.client.whatsapp.get_number_settings(1)
        self.assert_sent("GET", "whatsapp/numbers/1/settings")

    def test_update_number_settings_keeps_false(self) -> None:
        self.client.whatsapp.update_number_settings(1, agent_replies=False)
        self.assert_sent("PATCH", "whatsapp/numbers/1/settings",
                         json_data={'agent_replies': False})

    def test_register_number(self) -> None:
        self.client.whatsapp.register_number(1, "123456")
        self.assert_sent("POST", "whatsapp/numbers/1/register", json_data={'pin': '123456'})

    def test_list_blocked_contacts(self) -> None:
        self.client.whatsapp.list_blocked_contacts(1)
        self.assert_sent("GET", "whatsapp/numbers/1/blocked")

    def test_block_contacts(self) -> None:
        self.client.whatsapp.block_contacts(1, ["+15551234567"])
        self.assert_sent("POST", "whatsapp/numbers/1/blocked",
                         json_data={'customers': ['+15551234567']})

    def test_unblock_contacts(self) -> None:
        self.client.whatsapp.unblock_contacts(1, ["+15551234567"])
        self.assert_sent("POST", "whatsapp/numbers/1/blocked/remove",
                         json_data={'customers': ['+15551234567']})

    def test_get_number_insights(self) -> None:
        self.client.whatsapp.get_number_insights(1)
        self.assert_sent("GET", "whatsapp/numbers/1/insights")
        self.client.whatsapp.get_number_insights(1, days=7)
        self.assert_sent("GET", "whatsapp/numbers/1/insights", params={'days': 7})


class TestOmittedUserId(WireCase):
    def test_user_id_is_left_off_the_wire(self) -> None:
        cases = [
            (lambda: self.client.agent.unpublish(1), {}),
            (lambda: self.client.agent.publish_version(1, 2), {}),
            (lambda: self.client.bulk_call.update_report_variables(1, []),
             {'json_data': {'variable_config': []}}),
            (lambda: self.client.caller_memory.get_caller(4), {}),
            (lambda: self.client.integrations.list_calendly_event_types(2), {}),
            (lambda: self.client.integrations.update_calendly_integration(2, "u"),
             {'json_data': {'event_type_uri': 'u'}}),
            (lambda: self.client.workflow.cancel_executions(1, [4]),
             {'json_data': {'execution_ids': [4]}}),
        ]
        for send, expected in cases:
            send()
            call = self.request.call_args
            with self.subTest(path=call.args[1]):
                sent = {k: v for k, v in call.kwargs.items() if v not in (None, {})}
                self.assertEqual(sent, expected)
