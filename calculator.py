from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import ast
from typing import Optional

app = FastAPI()

# Serve static assets under /static to avoid shadowing API routes
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
	return FileResponse("static/index.html")


class CalcRequest(BaseModel):
	a: Optional[float] = None
	b: Optional[float] = None
	op: Optional[str] = None
	expression: Optional[str] = None


def _eval(node):
	if isinstance(node, ast.BinOp):
		left = _eval(node.left)
		right = _eval(node.right)
		if isinstance(node.op, ast.Add):
			return left + right
		if isinstance(node.op, ast.Sub):
			return left - right
		if isinstance(node.op, ast.Mult):
			return left * right
		if isinstance(node.op, ast.Div):
			return left / right
		if isinstance(node.op, ast.Mod):
			return left % right
		if isinstance(node.op, ast.Pow):
			return left ** right
		raise ValueError("Unsupported binary operator")
	if isinstance(node, ast.UnaryOp):
		val = _eval(node.operand)
		if isinstance(node.op, ast.USub):
			return -val
		if isinstance(node.op, ast.UAdd):
			return +val
		raise ValueError("Unsupported unary operator")
	if isinstance(node, ast.Constant):
		if isinstance(node.value, (int, float)):
			return node.value
		raise ValueError("Only numeric constants are allowed")
	if isinstance(node, ast.Num):
		return node.n
	raise ValueError("Unsupported expression")


def eval_expr(expr: str) -> float:
	parsed = ast.parse(expr, mode="eval")
	return _eval(parsed.body)


@app.post("/api/calc")
async def calc(req: CalcRequest):
	# Accept either a single arithmetic expression string or two operands + operator
	if req.expression:
		try:
			result = eval_expr(req.expression)
		except Exception as e:
			raise HTTPException(status_code=400, detail=str(e))
		return {"result": result}

	if req.a is None or req.b is None or req.op is None:
		raise HTTPException(status_code=400, detail="Provide 'expression' or 'a','b','op'")

	ops = {
		"+": lambda x, y: x + y,
		"-": lambda x, y: x - y,
		"*": lambda x, y: x * y,
		"/": lambda x, y: x / y,
		"%": lambda x, y: x % y,
		"**": lambda x, y: x ** y,
	}

	if req.op not in ops:
		raise HTTPException(status_code=400, detail="Unsupported operator")

	try:
		result = ops[req.op](req.a, req.b)
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))

	return {"result": result}


if __name__ == "__main__":
	import uvicorn

	uvicorn.run("calculator:app", host="127.0.0.1", port=8000, reload=True)
