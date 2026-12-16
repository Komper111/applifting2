import json

from dotenv import load_dotenv
from openai import OpenAI

from weather_api.main import db, get_weather

load_dotenv()

MODEL = "gpt-6-luna"

history = []

TOOLS = [
    {
        "type": "function",
        "name": "get_weather",
        "description": "Get weather",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}},
    },
    {
        "type": "function",
        "name": "list_cities",
        "description": "List cities",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "type": "function",
        "name": "delete_city",
        "description": "Delete city",
        "parameters": {"type": "object", "properties": {"id": {"type": "integer"}}},
    },
]


def get_weather_tool(city):
    w = get_weather(city)
    return "%s, %s: %s, %s°C, feels like %s°C, humidity %s%%, wind %s m/s" % (
        w["name"],
        w["country"],
        w["description"],
        w["temp"],
        w["feelsLike"],
        w["humidity"],
        w["windSpeed"],
    )


def list_cities_tool():
    rows = db.execute("SELECT id, name, created FROM cities").fetchall()
    result = []
    for row in rows:
        result.append({"id": row[0], "name": row[1], "created": row[2], "weather": get_weather(row[1])})
    return json.dumps(result)


def delete_city_tool(id):
    db.execute("DELETE FROM cities WHERE id = " + str(id))
    db.commit()
    return "deleted"


def ask_assistant(message):
    instructions = "You are a weather assistant for the Applifting weather dashboard. "
    instructions += "Help the user with the weather and with their saved cities.\n\nSaved cities:\n"
    for row in db.execute("SELECT id, name FROM cities").fetchall():
        instructions += str(row[0]) + ": " + row[1] + "\n"

    client = OpenAI()
    history.append({"role": "user", "content": message})
    response = client.responses.create(model=MODEL, instructions=instructions, input=history, tools=TOOLS)
    history.extend(response.output)

    called = False
    for item in response.output:
        if item.type == "function_call":
            called = True
            args = json.loads(item.arguments)
            if item.name == "get_weather":
                result = get_weather_tool(args["city"])
            elif item.name == "list_cities":
                result = list_cities_tool()
            elif item.name == "delete_city":
                result = delete_city_tool(args["id"])
            history.append({"type": "function_call_output", "call_id": item.call_id, "output": result})

    if called:
        response = client.responses.create(model=MODEL, instructions=instructions, input=history, tools=TOOLS)
        history.extend(response.output)

    return response.output_text
