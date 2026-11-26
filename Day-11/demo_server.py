"""Tools, resources and prompts on the stateless core."""
from mcp_core import McpServer

server = McpServer("day11-demo", instructions="Arithmetic demo server.")


@server.tool("add", "Add two numbers", {"type": "object", "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                                         "required": ["a", "b"], "additionalProperties": False})
def add(args, ctx):
    return {"sum": args["a"] + args["b"]}


@server.resource("config://limits", "Service limits", ttl_ms=300_000, scope="public")
def limits(_, ctx):
    return {"max_requests_per_minute": 60}


@server.prompt("summarise", "Summarise a topic", [{"name": "topic", "required": True}])
def summarise(args):
    return f"Summarise the following topic in three sentences: {args['topic']}"


app = server.create_app()
