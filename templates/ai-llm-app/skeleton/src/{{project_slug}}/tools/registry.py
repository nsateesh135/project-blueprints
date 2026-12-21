"""Tools the model may call (for agent use). Keep each tool small, validated and side-effect aware:
anything that writes or spends money needs a confirmation step."""

TOOLS: list[dict] = [
    # {
    #     "name": "lookup_order",
    #     "description": "Look up an order by id.",
    #     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}},
    #                      "required": ["order_id"], "additionalProperties": False},
    #     "strict": True,
    # },
]
