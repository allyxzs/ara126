.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara126 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara126 demo

grafico:
	./bin/ara126 grafico assets/grafico.svg

serve:
	./bin/ara126 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara126 grafico /tmp/ara126-grafico-check.svg
	diff assets/grafico.svg /tmp/ara126-grafico-check.svg
	./bin/ara126 demo > /dev/null
	./bin/ara126 analisar exemplo/texto.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
