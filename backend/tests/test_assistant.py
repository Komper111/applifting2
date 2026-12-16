import json
from collections.abc import Callable

from fastapi.testclient import TestClient

from conftest import FakeFunctionCall, FakeLLM, FakeResponse


def chat(client: TestClient, *messages: str) -> TestClient:
    roles = ["user", "assistant"]
    payload = {"messages": [{"role": roles[i % 2], "content": text} for i, text in enumerate(messages)]}
    return client.post("/chat", json=payload)


def test_runs_weather_tool_and_returns_answer(client: TestClient, fake_llm: FakeLLM) -> None:
    fake_llm.script = [
        FakeResponse(output=[FakeFunctionCall("get_weather", json.dumps({"city": "Prague,CZ", "units": "metric"}))]),
        FakeResponse(output_text="It is 21.5 °C in Prague."),
    ]

    response = chat(client, "What is the weather in Prague?")

    assert response.status_code == 200
    assert response.json() == {"reply": "It is 21.5 °C in Prague."}
    tool_output = fake_llm.calls[1]["input"][-1]
    assert tool_output["type"] == "function_call_output"
    assert json.loads(tool_output["output"])["temp"] == 21.5


def test_tools_are_read_only(client: TestClient, fake_llm: FakeLLM) -> None:
    fake_llm.script = [FakeResponse(output_text="Hi")]

    chat(client, "Hello")

    tool_names = {tool["name"] for tool in fake_llm.calls[0]["tools"]}
    assert tool_names == {"get_weather", "list_saved_cities"}


def test_model_cannot_delete_cities_by_calling_an_unknown_tool(client: TestClient, fake_llm: FakeLLM) -> None:
    fake_llm.script = [
        FakeResponse(output=[FakeFunctionCall("delete_city", json.dumps({"id": 1}))]),
        FakeResponse(output_text="I cannot do that."),
    ]

    assert chat(client, "Delete Prague").status_code == 200
    assert "Unknown tool" in fake_llm.calls[1]["input"][-1]["output"]
    assert len(client.get("/cities").json()) == 4


def test_saved_cities_are_not_in_the_instructions(client: TestClient, fake_llm: FakeLLM) -> None:
    fake_llm.script = [FakeResponse(output_text="Hi")]

    chat(client, "Hello")

    assert "Prague" not in fake_llm.calls[0]["instructions"]


def test_conversations_are_not_shared(client: TestClient, fake_llm: FakeLLM) -> None:
    fake_llm.script = [FakeResponse(output_text="A"), FakeResponse(output_text="B")]

    chat(client, "My secret is 42")
    chat(client, "What is my secret?")

    assert "42" not in fake_llm.sent_text(call=1)


def test_history_is_sent_by_the_client(client: TestClient, fake_llm: FakeLLM) -> None:
    fake_llm.script = [FakeResponse(output_text="Still sunny.")]

    chat(client, "Weather in Prague?", "Sunny, 21 °C.", "And now?")

    assert [m["content"] for m in fake_llm.calls[0]["input"]] == ["Weather in Prague?", "Sunny, 21 °C.", "And now?"]


def test_gives_up_after_max_tool_rounds(make_client: Callable[..., TestClient], fake_llm: FakeLLM) -> None:
    client = make_client(assistant_max_tool_rounds=2)
    call = FakeFunctionCall("list_saved_cities", "{}")
    fake_llm.script = [FakeResponse(output=[call]), FakeResponse(output=[call])]

    assert chat(client, "Loop forever").status_code == 502


def test_without_openai_key_chat_is_503(make_client: Callable[..., TestClient]) -> None:
    client = make_client(with_llm=False)

    assert chat(client, "Hello").status_code == 503


def test_rejects_empty_and_oversized_input(client: TestClient) -> None:
    assert client.post("/chat", json={"messages": []}).status_code == 422
    assert chat(client, "x" * 2001).status_code == 422
    assert chat(client, *["hi"] * 21).status_code == 422
