"""ADK transport ownership regressions with no model calls."""
import pytest
from fastapi.testclient import TestClient
from google.adk.runners import Runner
from starlette.websockets import WebSocketDisconnect

from kinguard import webauth
from kinguard.tools import onboarding_tools


@pytest.mark.parametrize('route', ['/run', '/run_sse', '/run/'])
def test_run_identity_boundary(monkeypatch, route):
    from kinguard.server import app
    pid = onboarding_tools.create_parent_profile(name='Audit', age=72, city='Test', lat=8, lon=78, chronic_conditions=[], allergies=[])['profile']['parent_id']
    onboarding_tools.record_family_contact(pid, name='A', relationship='son', whatsapp_e164='+14155550142', timezone_name='UTC', is_primary=True, consent_purposes=['status_updates'], email='a@example.com')
    monkeypatch.setattr(webauth, 'verify_google_identity', lambda _: {'email': 'a@example.com', 'sub': 'subject-A'})
    seen = []
    async def runner(self, **kwargs):
        seen.append(kwargs['user_id'])
        if False:
            yield
    monkeypatch.setattr(Runner, 'run_async', runner)
    client = TestClient(app)
    headers = {'Authorization': 'Bearer audit.identity'}
    payload = {'app_name': 'kinguard', 'user_id': 'victim', 'session_id': 'synthetic', 'new_message': {'role': 'user', 'parts': [{'text': 'test'}]}}
    assert client.post(route, json=payload, headers=headers).status_code == 403
    assert not seen
    assert client.post(route, json=payload).status_code == 401
    for identity in ['a@example.com', 'subject-A']:
        payload['user_id'] = identity
        created = client.post(f'/apps/kinguard/users/{identity}/sessions', json={}, headers=headers)
        assert created.status_code == 200
        payload['session_id'] = created.json()['id']
        response = client.post(route, json=payload, headers=headers)
        assert response.status_code == 200
        assert seen[-1] == identity
    assert client.post(route, json=[], headers=headers).status_code == 400

@pytest.mark.parametrize('headers', [{}, {'Authorization': 'Bearer ' + webauth.DEMO_TOKEN}])
def test_live_transport_disabled(headers):
    from kinguard.server import app
    with (
        pytest.raises(WebSocketDisconnect) as error,
        TestClient(app).websocket_connect('/run_live?app_name=kinguard&user_id=victim&session_id=synthetic', headers=headers),
    ):
        pytest.fail('Live transport must not accept connections')
    assert error.value.code == 1008
