"""General-purpose utility tools (safe calculator and timezone clock)."""
import ast
from datetime import datetime
import json
import operator
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent too large")
        return float(_BINARY_OPS[type(node.op)](left, right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return float(_UNARY_OPS[type(node.op)](_eval_node(node.operand)))
    raise ValueError(f"Unsupported expression element: {type(node).__name__}")


def calculate(expression: str) -> str:
    """Safely evaluate a mathematical arithmetic expression.

    Args:
        expression: Arithmetic expression such as "12 * (4 + 5) / 3".

    Returns:
        JSON string with the expression and numeric result, or an "error" field.
    """
    try:
        tree = ast.parse(expression.strip(), mode="eval")
        result = _eval_node(tree)
        if result.is_integer():
            value: int | float = int(result)
        else:
            value = round(result, 10)
        return json.dumps({"expression": expression, "result": value})
    except (SyntaxError, ValueError, ZeroDivisionError) as exc:
        return json.dumps({"error": f"Calculation failed: {exc}"})


def get_current_time(timezone_name: str = "UTC") -> str:
    """Get the current date and time for a given IANA timezone.

    Args:
        timezone_name: IANA timezone name, e.g. "UTC", "Asia/Kolkata", "America/New_York".

    Returns:
        JSON string with timezone, ISO timestamp, and formatted date/time,
        or an "error" field if the timezone is invalid.
    """
    try:
        tz = ZoneInfo(timezone_name)
        now = datetime.now(tz)
        return json.dumps({
            "timezone": timezone_name,
            "iso": now.isoformat(),
            "formatted": now.strftime("%Y-%m-%d %H:%M:%S %Z"),
        })
    except (ZoneInfoNotFoundError, ValueError) as exc:
        return json.dumps({"error": f"Invalid timezone '{timezone_name}': {exc}"})
