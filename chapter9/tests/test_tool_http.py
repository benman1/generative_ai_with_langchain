import httpx
from langchain_core.tools import tool


def make_fee_tool(client: httpx.Client):
    """The HTTP client is a parameter, so a test can hand in one that never leaves the process."""

    @tool
    def change_fee(route: str) -> str:
        """Return the change fee for a route from the fees API."""
        response = client.get(f"/fees/{route}", timeout=5)
        if response.status_code == 404:
            return f"No fee is listed for {route}."
        response.raise_for_status()
        return f"{route}: {response.json()['gbp']} GBP"

    return change_fee


def mocked_client(handler):
    return httpx.Client(
        base_url="https://fees.example.test", transport=httpx.MockTransport(handler)
    )


def test_tool_reads_the_fee_from_the_api_response():
    seen = []

    def handler(request):
        seen.append(request.url.path)
        return httpx.Response(200, json={"gbp": 40})

    tool_under_test = make_fee_tool(mocked_client(handler))
    assert tool_under_test.invoke({"route": "LHR-KEF"}) == "LHR-KEF: 40 GBP"
    assert seen == ["/fees/LHR-KEF"]


def test_unknown_route_becomes_a_message_the_model_can_use_not_an_exception():
    tool_under_test = make_fee_tool(mocked_client(lambda request: httpx.Response(404)))
    assert tool_under_test.invoke({"route": "XXX-YYY"}) == "No fee is listed for XXX-YYY."


def test_server_error_surfaces_instead_of_being_swallowed():
    tool_under_test = make_fee_tool(mocked_client(lambda request: httpx.Response(503)))
    try:
        tool_under_test.invoke({"route": "LHR-KEF"})
    except httpx.HTTPStatusError as error:
        assert error.response.status_code == 503
    else:
        raise AssertionError("a 503 must not look like a fee")
