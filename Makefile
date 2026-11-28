PY=.venv/bin/python
setup:
	python3 -m venv .venv && .venv/bin/pip install -q pyyaml numpy scipy fastapi uvicorn httpx pytest
test:
	$(PY) -m pytest -q tests
demo:
	$(PY) -c "from radar.fixtures_demo import write; from radar.pipeline import demo_run; write(); demo_run()"
	$(PY) -m radar.benchmark > /dev/null
	$(PY) -m uvicorn server.main:app --port 8000
weekly:
	$(PY) -m radar.weekly $(HANDLES)
benchmark:
	$(PY) -m radar.benchmark
