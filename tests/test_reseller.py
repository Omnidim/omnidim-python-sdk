import io
import os
import tempfile
import unittest
import warnings
from datetime import date, datetime
from unittest.mock import Mock, patch

from omnidimension import Client


def make_client():
    client = Client('x' * 12)
    client.request = Mock(return_value={"status": 200, "json": {}})
    return client


class TestKycRequirements(unittest.TestCase):
    def setUp(self):
        self.client = make_client()

    def test_carrier_omitted_by_default(self):
        self.client.reseller.kyc_requirements(region="IN")
        params = self.client.request.call_args.kwargs['params']
        self.assertNotIn('carrier', params)

    def test_carrier_forwarded_when_given(self):
        self.client.reseller.kyc_requirements(region="IN", carrier="carrier-1")
        params = self.client.request.call_args.kwargs['params']
        self.assertEqual(params['carrier'], 'carrier-1')

    def test_positional_call_still_works(self):
        self.client.reseller.kyc_requirements("IN")
        params = self.client.request.call_args.kwargs['params']
        self.assertEqual(params['region'], 'IN')
        self.assertNotIn('carrier', params)


class TestSubmitKycStep(unittest.TestCase):
    def setUp(self):
        self.client = make_client()

    def test_carrier_forwarded_when_given(self):
        self.client.reseller.submit_kyc_step(
            step="register", user_id=456, region="IN", carrier="carrier-1", full_name="Jane")
        body = self.client.request.call_args.kwargs['json_data']
        self.assertEqual(body['carrier'], 'carrier-1')
        self.assertEqual(body['full_name'], 'Jane')

    def test_carrier_omitted_by_default(self):
        self.client.reseller.submit_kyc_step(step="register", user_id=456, region="IN")
        body = self.client.request.call_args.kwargs['json_data']
        self.assertNotIn('carrier', body)

    def test_positional_call_still_works(self):
        # step, user_id, region positions must not shift; extra fields
        # still land in the body via **fields.
        self.client.reseller.submit_kyc_step("register", 456, "IN", full_name="Jane")
        body = self.client.request.call_args.kwargs['json_data']
        self.assertEqual(body['user_id'], 456)
        self.assertEqual(body['region'], 'IN')
        self.assertEqual(body['full_name'], 'Jane')
        self.assertNotIn('carrier', body)


if __name__ == '__main__':
    unittest.main()


class TestSubmitKycStepReturnUrl(unittest.TestCase):
    def test_return_url_is_sent_on_a_redirect_step(self):
        client = make_client()
        client.reseller.submit_kyc_step(
            "verify-aadhaar", 456, "IN", carrier="carrier-2-new",
            return_url="https://app.example.com/kyc/done")
        body = client.request.call_args.kwargs['json_data']
        self.assertEqual(body['return_url'], "https://app.example.com/kyc/done")


PDF = b'%PDF-1.7\n' + b'x' * 10


class TestUploadKycDocument(unittest.TestCase):
    def setUp(self):
        self.client = make_client()

    def _sent(self):
        kwargs = self.client.request.call_args.kwargs
        return self.client.request.call_args.args, kwargs

    def test_bytes_go_as_multipart_with_the_form_fields(self):
        self.client.reseller.upload_kyc_document(
            "upload-pan", 456, "IN", PDF, filename="pan.pdf", carrier="carrier-2-new")
        args, kwargs = self._sent()
        self.assertEqual(args, ("POST", "reseller/kyc/steps/upload-pan"))
        self.assertEqual(kwargs['files'], {'document': ('pan.pdf', PDF)})
        self.assertEqual(kwargs['data'],
                         {'user_id': 456, 'region': 'IN', 'carrier': 'carrier-2-new'})
        self.assertIsNone(kwargs.get('json_data'))

    def test_a_path_is_read_and_named_after_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "my pan card.pdf")
            with open(path, "wb") as handle:
                handle.write(PDF)
            self.client.reseller.upload_kyc_document("upload-pan", 456, "IN", path)
        self.assertEqual(self._sent()[1]['files'], {'document': ('my pan card.pdf', PDF)})

    def test_an_open_file_is_read_and_named_after_the_file(self):
        handle = io.BytesIO(PDF)
        handle.name = "/tmp/scans/aadhaar.pdf"
        self.client.reseller.upload_kyc_document("upload-aadhaar", 456, "IN", handle)
        self.assertEqual(self._sent()[1]['files'], {'document': ('aadhaar.pdf', PDF)})

    def test_carrier_omitted_by_default(self):
        self.client.reseller.upload_kyc_document(
            "upload-pan", 456, "IN", PDF, filename="pan.pdf")
        self.assertNotIn('carrier', self._sent()[1]['data'])

    def test_bytes_need_a_filename(self):
        with self.assertRaises(ValueError):
            self.client.reseller.upload_kyc_document("upload-pan", 456, "IN", PDF)

    def test_required_arguments(self):
        for args in (("", 456, "IN", PDF), ("upload-pan", None, "IN", PDF),
                     ("upload-pan", 456, "", PDF), ("upload-pan", 456, "IN", None)):
            with self.subTest(args=args[:3]):
                with self.assertRaises(ValueError):
                    self.client.reseller.upload_kyc_document(*args, filename="pan.pdf")


class TestClientMultipart(unittest.TestCase):
    """The client forced a JSON content type on every call, so no file could be
    sent. A multipart call must leave the boundary header to requests."""

    def test_files_go_as_multipart_not_json(self):
        client = Client('x' * 12)
        response = Mock(status_code=200, content=b'{}')
        response.json.return_value = {}
        with patch('omnidimension.client.requests.request', return_value=response) as req:
            client.post("reseller/kyc/steps/upload-pan", data={'user_id': 1},
                        files={'document': ('pan.pdf', PDF)})
        kwargs = req.call_args.kwargs
        self.assertEqual(kwargs['files'], {'document': ('pan.pdf', PDF)})
        self.assertEqual(kwargs['data'], {'user_id': 1})
        self.assertIsNone(kwargs['json'])
        self.assertNotIn('Content-Type', kwargs['headers'])

    def test_json_posts_are_unchanged(self):
        client = Client('x' * 12)
        response = Mock(status_code=200, content=b'{}')
        response.json.return_value = {}
        with patch('omnidimension.client.requests.request', return_value=response) as req:
            client.post("agents/create", data={'name': 'a'})
        kwargs = req.call_args.kwargs
        self.assertEqual(kwargs['json'], {'name': 'a'})
        self.assertEqual(kwargs['headers']['Content-Type'], 'application/json')


class TestIdentityAndClientAccess(unittest.TestCase):
    def setUp(self):
        self.client = make_client()

    def sent(self):
        call = self.client.request.call_args
        return call.args[0], call.args[1], call.kwargs.get('json_data')

    def test_get_identity(self):
        self.client.reseller.get_identity()
        self.assertEqual(self.sent()[:2], ("GET", "reseller/identity"))

    def test_save_identity_sends_only_given_fields(self):
        self.client.reseller.save_identity(platform_name="Acme Voice", primary_color="#1976d2")
        method, path, body = self.sent()
        self.assertEqual((method, path), ("POST", "reseller/identity/save"))
        self.assertEqual(body, {"platform_name": "Acme Voice", "primary_color": "#1976d2"})

    def test_save_identity_smtp(self):
        self.client.reseller.save_identity_smtp(
            host="smtp.acme.example", port=587, username="u", password="p",
            encryption="ssl", from_email="hello@acme.example")
        method, path, body = self.sent()
        self.assertEqual((method, path), ("POST", "reseller/identity/smtp/save"))
        self.assertEqual(set(body), {"host", "port", "username", "password", "encryption", "from_email"})

    def test_test_identity_smtp_omits_blank_password(self):
        self.client.reseller.test_identity_smtp(host="smtp.acme.example", port=587, username="u")
        method, path, body = self.sent()
        self.assertEqual((method, path), ("POST", "reseller/identity/smtp/test"))
        self.assertEqual(set(body), {"host", "port", "username"})

    def test_disable_identity_smtp(self):
        self.client.reseller.disable_identity_smtp()
        method, path, body = self.sent()
        self.assertEqual((method, path), ("POST", "reseller/identity/smtp/disable"))
        self.assertIsNone(body)

    def test_set_client_access_user(self):
        self.client.reseller.set_client_access(blocked=False, user_id=1234)
        method, path, body = self.sent()
        self.assertEqual((method, path), ("POST", "reseller/users/access"))
        self.assertEqual(body, {"blocked": False, "user_id": 1234})

    def test_set_client_access_organization_with_detach(self):
        self.client.reseller.set_client_access(
            blocked=True, organization_id=5678, detach_numbers=True)
        body = self.sent()[2]
        self.assertEqual(body, {"blocked": True, "organization_id": 5678, "detach_numbers": True})

    def test_set_client_access_refuses_bad_target_or_blocked(self):
        with self.assertRaises(ValueError):
            self.client.reseller.set_client_access(blocked=True)
        with self.assertRaises(ValueError):
            self.client.reseller.set_client_access(blocked=True, user_id=1, organization_id=2)
        with self.assertRaises(ValueError):
            self.client.reseller.set_client_access(blocked="false", user_id=1)


class TestClientRelease(unittest.TestCase):
    def setUp(self):
        self.client = make_client()

    def test_preview_sends_organization_id(self):
        self.client.reseller.preview_client_release(5678)
        method, path = self.client.request.call_args.args
        params = self.client.request.call_args.kwargs['params']
        self.assertEqual((method, path), ("GET", "reseller/clients/release-preview"))
        self.assertEqual(params, {'organization_id': 5678})

    def test_release_requires_organization_id(self):
        with self.assertRaises(ValueError):
            self.client.reseller.release_client(None)

    def test_release_sends_organization_id(self):
        self.client.reseller.release_client(5678)
        method, path = self.client.request.call_args.args
        body = self.client.request.call_args.kwargs['json_data']
        self.assertEqual((method, path), ("POST", "reseller/clients/release"))
        self.assertEqual(body, {'organization_id': 5678})


class TestChildApiKeys(unittest.TestCase):
    def setUp(self):
        self.client = make_client()

    def test_issue_sends_user_and_name(self):
        self.client.reseller.issue_child_api_key(1234, "n8n")
        method, path = self.client.request.call_args.args
        body = self.client.request.call_args.kwargs['json_data']
        self.assertEqual((method, path), ("POST", "reseller/users/api-keys"))
        self.assertEqual(body, {'user_id': 1234, 'name': 'n8n'})

    def test_revoke_sends_user_and_key_id(self):
        self.client.reseller.revoke_child_api_key(1234, 0)
        method, path = self.client.request.call_args.args
        body = self.client.request.call_args.kwargs['json_data']
        self.assertEqual((method, path), ("POST", "reseller/users/api-keys/revoke"))
        self.assertEqual(body, {'user_id': 1234, 'api_key_id': 0})


class TestUsage(unittest.TestCase):
    def setUp(self):
        self.client = make_client()

    def test_overview_sends_only_the_window_given(self):
        self.client.reseller.usage(month="2026-09")
        args, kwargs = self.client.request.call_args
        self.assertEqual(args, ("GET", "reseller/usage"))
        self.assertEqual(kwargs['params'], {'month': '2026-09'})

    def test_client_usage_names_the_client_in_the_path(self):
        self.client.reseller.client_usage(5678, date_from="2026-09-01", date_to="2026-09-15")
        args, kwargs = self.client.request.call_args
        self.assertEqual(args, ("GET", "reseller/usage/clients/5678"))
        self.assertEqual(kwargs['params'],
                         {'date_from': '2026-09-01', 'date_to': '2026-09-15'})


class TestCreditLogs(unittest.TestCase):
    def test_sends_the_names_the_api_reads(self):
        client = make_client()
        client.reseller.credit_logs(page=2, page_size=50, start_date="2026-09-01", end_date="2026-09-30")
        self.assertEqual(client.request.call_args.kwargs['params'], {
            'page': 2, 'page_size': 50, 'date_from': '2026-09-01', 'date_to': '2026-09-30'})

    def params(self, **asked):
        client = make_client()
        client.reseller.credit_logs(**asked)
        return client.request.call_args.kwargs['params']

    def test_a_plain_call_leaves_the_page_size_to_the_api(self):
        self.assertEqual(self.params(), {'page': 1})

    def test_no_page_is_the_first_page(self):
        for page in (0, None):
            self.assertNotIn('page', self.params(page=page))

    def test_a_date_object_is_sent_as_a_day(self):
        for day in (date(2026, 9, 1), datetime(2026, 9, 1, 13, 45)):
            self.assertEqual(self.params(start_date=day, end_date=day),
                             {'page': 1, 'date_from': '2026-09-01', 'date_to': '2026-09-01'})

    def test_a_date_the_api_refuses_is_left_out_with_a_warning(self):
        for day in ('2026/09/01', '2026-09-01T00:00:00Z', 20260901):
            with self.assertWarnsRegex(UserWarning, 'YYYY-MM-DD'):
                self.assertEqual(self.params(start_date=day), {'page': 1})

    def test_an_empty_date_is_no_filter(self):
        with warnings.catch_warnings():
            warnings.simplefilter('error')
            self.assertEqual(self.params(start_date='', end_date=''), {'page': 1})
